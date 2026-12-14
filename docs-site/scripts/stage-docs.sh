#!/usr/bin/env bash
# Stages monorepo docs into Starlight's content dir, ensuring every
# Markdown file has the frontmatter Starlight requires (title, description).
set -euo pipefail
cd "$(dirname "$0")/.."

DEST="src/content/docs"
PROJECTS=(
  "argus:common/argus/src/docs"
  "hermes:apps/hermes/src/docs"
)

# 1. Copy project docs into the content collection
for LANG in en fr; do
  mkdir -p "$DEST/$LANG"
  rm -rf "$DEST/$LANG/argus" "$DEST/$LANG/hermes"

  for entry in "${PROJECTS[@]}"; do
    name="${entry%%:*}"; src="${entry#*:}"
    mkdir -p "$DEST/$LANG/$name"
    if [ -d "../$src/$LANG" ]; then
        cp -r "../$src/$LANG/." "$DEST/$LANG/$name/"
    else
        echo "warn: no '$LANG' folder in $src — untranslated pages should be copied from en/ instead"
    fi

    # Landing page now lives with the docs: ../$src/$LANG/$name.md
    landing="../$src/$LANG/$name.md"
    if [ -f "$landing" ]; then
    rm -f "$DEST/$LANG/$name/$name.md"
    cp "$landing" "$DEST/$LANG/$name/index.md"
    elif [ "$LANG" != "en" ]; then
    echo "info: no $LANG landing page for $name — Starlight will fall back to English"
    fi
    if [ -f "$landing" ]; then
      # The bulk copy above already brought $name.md in; remove it so it
      # doesn't build a duplicate '/<lang>/<name>/<name>/' route next to
      # the staged index.md.
      rm -f "$DEST/$LANG/$name/$name.md"
      cp "$landing" "$DEST/$LANG/$name/index.md"
    else
      echo "warn: no landing page for $name/$LANG"
    fi
  done

  # Home page is site-owned, so it stays in src/landing-pages
  if [ -f "src/landing-pages/$LANG/home.md" ]; then
    cp "src/landing-pages/$LANG/home.md" "$DEST/$LANG/index.md"
  else
    echo "warn: no home page for $LANG"
  fi
done


# 2. Normalize readme.md -> index.md (directory landing pages)
python3 - <<'PYEOF'
import re
from pathlib import Path

DOCS = Path("src/content/docs")
renames, conflicts, removed_h1 = [], [], []

for d in sorted({p.parent for p in DOCS.rglob("*.md")}):
    index = d / "index.md"
    readme = next((d / f for f in ("readme.md", "README.md", "Readme.md")
                   if (d / f).exists()), None)

    if readme is None:
        continue
    if index.exists():
        # Both present: index.md wins, README content would shadow it — flag loudly
        conflicts.append(readme.relative_to(DOCS).as_posix())
        continue

    # Drop a leading H1 so it doesn't duplicate the Starlight-rendered title,
    # since the frontmatter pass derives the title from it
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"^#\s+.+?\n", "", text, count=1)
    index.write_text(text, encoding="utf-8")
    readme.unlink()
    renames.append(index.relative_to(DOCS).as_posix())

# Rewrite relative links pointing at readme files -> index.md
LINK_RE = re.compile(
    r"""
    (\]\()                          # '](' of a markdown link
    ((?:\.\.?/|/)?[^)#\s]*?)        # the URL part before 'readme'
    (r(?:eadme|EADME|eadme)(\.md)?) # readme.md - case variants
    (\#[^)\s]*)?                    # optional anchor ('#' escaped for VERBOSE)
    (?=\)|\s)                       # stop at ')' or whitespace
    """,
    re.IGNORECASE | re.VERBOSE,
)
fix_count = 0
DOCS_ROOT = DOCS.resolve()

for f in DOCS.rglob("*.md"):
    text = f.read_text(encoding="utf-8")

    def repl(m):
        base, anchor = m.group(2), m.group(5) or ""
        target_path = base + m.group(3) + (m.group(4) or "")
        if not target_path:
            return m.group(0)
        resolved = (f.parent / target_path).resolve()
        if DOCS_ROOT not in resolved.parents:
            return m.group(0)
        # A readme was only renamed in dirs where an index.md now exists;
        # staging flattened the tree, so links can resolve "inside" DOCS
        # to places that were never touched. Verify the rename happened.
        if not (resolved.parent / "index.md").exists():
            return m.group(0)
        return f"{m.group(1)}{base}index.md{anchor.replace('.md', '')}"

    new = LINK_RE.sub(repl, text)
    if new != text:
        f.write_text(new, encoding="utf-8")
        fix_count += 1

print(f"Landing pages created from READMEs: {len(renames)}")
for r in renames:
    print(f"  {r}")
if conflicts:
    print(f"WARN: both index.md and README present (index.md kept):")
    for c in conflicts:
        print(f"  {c}")
print(f"Links rewritten to index.md: {fix_count} files")
PYEOF

# 3. Re-point links that leave the docs site to GitHub source views
export DOCS_REPO_URL="${DOCS_REPO_URL:-https://github.com/impact-initiatives/jive}"
export DOCS_REPO_BRANCH="${DOCS_REPO_BRANCH:-main}"
export DOCS_PROJECT_MAP="argus=common/argus/src/docs,hermes=apps/hermes/src/docs"
export DOCS_PROJECT_ROOT_MAP="argus=common/argus,hermes=apps/hermes"

python3 - <<'PYEOF'
import os, posixpath, re
from pathlib import Path
from urllib.parse import urlparse

DOCS = Path("src/content/docs")
REPO_URL = os.environ.get("DOCS_REPO_URL", "").rstrip("/")
REPO_ROOT = Path("..").resolve()
BRANCH = os.environ.get("DOCS_REPO_BRANCH", "main")
PROJECT_MAP = dict(kv.split("=", 1) for kv in
                   os.environ.get("DOCS_PROJECT_MAP", "").split(",") if "=" in kv)
ROOT_MAP = dict(kv.split("=", 1) for kv in
                os.environ.get("DOCS_PROJECT_ROOT_MAP", "").split(",") if "=" in kv)
LANDING_SRC = Path("src/landing-pages")   # home pages only, now

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
LINK_RE = re.compile(r"(\[[^\]]*\]\()([^)\s]+?)(\))")
rewritten, unresolvable = [], []

def astro_slug(part):
    # Mirrors Astro's slugs closely enough for typical file names:
    # lowercase, trim, spaces -> hyphens.
    part = re.sub(r"\s+", "-", part.strip().lower())
    return part

def staged_route(staged):
    """Route URL Starlight will serve a staged docs path at."""
    d, base = posixpath.split(staged)
    stem, ext = posixpath.splitext(base)
    if ext.lower() == ".md":
        segs = [astro_slug(s) for s in d.split("/") if s]
        if stem.lower() == "index":
            return "/".join(segs + [""]) or "/"
        return "/".join(segs + [astro_slug(stem), ""])
    return staged     

def repo_exists(p):
    return (REPO_ROOT / p).exists()

def resolve(file_rel, target):
    p = urlparse(target)
    if p.scheme or p.netloc or target.startswith("#"):
        return None
    path, frag = p.path, (f"#{p.fragment}" if p.fragment else "")

    parts = file_rel.split("/")
    lang = parts[0]

    if file_rel.endswith("/index.md") and len(parts) == 2:
        # Site home page: links are written against src/landing-pages/<lang>/home.md
        target_abs = (LANDING_SRC / lang / path).resolve()
        if not target_abs.exists() or REPO_ROOT not in target_abs.parents:
            return None                      # route-style site link — leave alone
        repo_target = target_abs.relative_to(REPO_ROOT).as_posix()
    else:
        proj = parts[1]
        src_root = PROJECT_MAP.get(proj)
        if not src_root:
            unresolvable.append((file_rel, target, "no repo mapping configured"))
            return None

        if parts[2:] == ["index.md"]:
            # Project landing page, authored at <src_docs>/<lang>/<proj>.md.
            # A fr page may have been staged from the en copy, so look in
            # both language folders for the real source file.
            repo_file = next((posixpath.join(src_root, l, f"{proj}.md")
                              for l in (lang, "en")
                              if repo_exists(posixpath.join(src_root, l, f"{proj}.md"))),
                             None)
            if repo_file is None:
                # Legacy fallback: README-derived section landing page
                proj_root = ROOT_MAP.get(proj)
                if not proj_root:
                    unresolvable.append((file_rel, target, "no landing page or project-root mapping"))
                    return None
                repo_file = posixpath.join(proj_root, "readme.md")
        else:
            repo_file = posixpath.join(src_root, lang, *parts[2:])
        repo_target = posixpath.normpath(
            posixpath.join(posixpath.dirname(repo_file), path))

    # Case A: target inside ANY project's staged docs subtree -> site route
    for other_proj, other_src in PROJECT_MAP.items():
        m = re.match(rf"^{re.escape(other_src)}/(en|fr)/(.+)$", repo_target)
        if m and repo_exists(repo_target):
            # A project's landing page <proj>.md stages as <proj>/index.md
            if m.group(2) == f"{other_proj}.md":
                staged_target = f"{m.group(1)}/{other_proj}/index.md"
            else:
                staged_target = f"{m.group(1)}/{other_proj}/{m.group(2)}"
            cur_dir = staged_route(file_rel).rstrip("/")
            tgt = staged_route(staged_target)
            if tgt.endswith("/"):
                rel = posixpath.relpath(tgt.rstrip("/"), cur_dir)
                return f"{rel}/{frag}"
            rel = posixpath.relpath(tgt, cur_dir)
            return f"{rel}{frag}"

    # Case B: outside any staged subtree -> point at GitHub
    if repo_target.startswith("../"):
        unresolvable.append((file_rel, target, "escapes repo root"))
        return None
    if not repo_exists(repo_target):
        # Doesn't exist relative to the source file, so treat it as a
        # route-style link and leave it untouched.
        unresolvable.append((file_rel, target, "target not found in repo (left unchanged)"))
        return None

    ext = posixpath.splitext(repo_target)[1].lower()
    abs_target = REPO_ROOT / repo_target
    if ext in IMAGE_EXT:
        kind = "raw"
    elif abs_target.is_dir() or repo_target.endswith("/"):
        kind = "tree"
    else:
        kind = "blob"
    if REPO_URL:
        return f"{REPO_URL}/{kind}/{BRANCH}/{repo_target}{frag}"
    unresolvable.append((file_rel, target, "no DOCS_REPO_URL configured"))
    return None

for f in DOCS.rglob("*.md"):
    rel = f.relative_to(DOCS).as_posix()
    text = f.read_text(encoding="utf-8")

    def repl(m, rel=rel):
        new = resolve(rel, m.group(2))
        if new is None:
            return m.group(0)
        rewritten.append((rel, m.group(2), new))
        return f"{m.group(1)}{new}{m.group(3)}"

    new = LINK_RE.sub(repl, text)
    if new != text:
        f.write_text(new, encoding="utf-8")

print(f"Links re-pointed to GitHub: {len(rewritten)}")
for rel, old, new in rewritten:
    print(f"  {rel}: {old}  ->  {new}")
if unresolvable:
    print(f"WARN: links needing attention: {len(unresolvable)}")
    for rel, old, why in unresolvable:
        print(f"  {rel}: {old}  ({why})")
PYEOF

# 4. Ensure required frontmatter on every staged page
python3 - <<'PYEOF'
import re
from pathlib import Path

HOME_PAGES = {"index.md"}          # hand-written pages you maintain yourself
DOCS = Path("src/content/docs")
synthetic = []
LEADING_HEADING_RE = re.compile(r"\s*(#{1,2})\s+(.+?)\s*$", re.MULTILINE)

def title_from_heading_or_name(text, path):
    m = LEADING_HEADING_RE.match(text)
    if m:
        return m.group(2).strip(), m
    stem = path.stem
    if stem.lower() == "index":
        stem = path.parent.name
    pretty = " ".join(w.capitalize() for w in re.split(r"[-_ ]+", stem) if w)
    return pretty or "Untitled", None

def description_from_body(body):
    """Fallback: first non-heading paragraph, markdown stripped, truncated."""
    for para in re.split(r"\n\s*\n", body):
        p = para.strip()
        if p and not p.startswith(("#", "```", "|", "-", ">")):
            p = re.sub(r"[`*_\[\]]|!\[[^\]]*\]\([^)]*\)", "", p)      # md markup
            p = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", p)             # links -> text
            p = " ".join(p.split())                                     # collapse ws
            if len(p) > 155:
                p = p[:152].rsplit(" ", 1)[0] + "…"
            return p
    return ""

def yaml_quote(value):
    """Emit a safe YAML scalar: always double-quoted, with escaping."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'

def split_frontmatter(text):
    if re.match(r"^---\s*\n", text):
        m = re.search(r"\n---\s*\n", text)
        if m:
            end = m.end()
            return text[:end], text[end:]
    return None, text

for f in sorted(DOCS.rglob("*.md")):
    rel = f.relative_to(DOCS).as_posix()
    if rel in HOME_PAGES:                 # e.g. en/index.md, fr/index.md — you write these
        continue
    text = f.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)

    if fm:
        if not re.search(r"^title:", fm, re.MULTILINE):
            title, _ = title_from_heading_or_name(body, f)
            fm = fm.replace("---", f"---\ntitle: {yaml_quote(title)}", 1)
            synthetic.append((rel, "title"))
        if not re.search(r"^description:", fm, re.MULTILINE):
            desc = description_from_body(body)
            if desc:
                fm = fm.replace("\n---", f"\ndescription: {yaml_quote(desc)}\n---", 1)
                synthetic.append((rel, "description"))
        new = fm + body
    else:
        # No frontmatter at all: synthesize it
        title, heading_match = title_from_heading_or_name(body, f)
        if heading_match:
            body = body[heading_match.end():].lstrip("\n")
        desc = description_from_body(body)
        new = "---\n"
        new += f"title: {yaml_quote(title)}\n"
        if desc:
            new += f"description: {yaml_quote(desc)}\n"
        new += "---\n\n" + body.lstrip("\n")
        synthetic.append((rel, "title" + ("+description" if desc else "")))

    if new != text:
        f.write_text(new, encoding="utf-8")

print(f"Checked {sum(1 for _ in DOCS.rglob('*.md'))} pages; "
      f"frontmatter injected into {len(synthetic)}:")
for rel, what in synthetic:
    print(f"  {rel}  (added: {what})")
PYEOF

echo "Staged docs into docs-site/$DEST/"