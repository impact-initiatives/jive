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

    # Project-root README becomes the section landing page
    projroot="../${src%/src/docs}"
    readme="$(ls "$projroot"/readme.md "$projroot"/README.md "$projroot"/Readme.md 2>/dev/null | head -1 || true)"
    locreadme="$(ls "$projroot"/readme.$LANG.md "$projroot"/README.$LANG.md 2>/dev/null | head -1 || true)"
    if [ -n "$locreadme" ]; then
        cp "$locreadme" "$DEST/$LANG/$name/readme.md"
    elif [ -n "$readme" ]; then
        [ "$LANG" = "fr" ] && echo "warn: no French README for $name — staging English one"
        cp "$readme" "$DEST/$LANG/$name/readme.md"
    else
        echo "warn: no project-root README found for $name"
    fi
    done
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
BRANCH = os.environ.get("DOCS_REPO_BRANCH", "main")
PROJECT_MAP = dict(kv.split("=", 1) for kv in
                   os.environ.get("DOCS_PROJECT_MAP", "").split(",") if "=" in kv)

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}
LINK_RE = re.compile(r"(\[[^\]]*\]\()([^)\s]+?)(\))")   # inline links AND images
LANGS = {"en", "fr"}
ROOT_MAP = dict(kv.split("=", 1) for kv in
                os.environ.get("DOCS_PROJECT_ROOT_MAP", "").split(",") if "=" in kv)
rewritten, unresolvable = [], []

def staged_route(staged):
    """Directory-style route URL for a staged docs path."""
    d, base = posixpath.split(staged)
    stem, ext = posixpath.splitext(base)
    if ext.lower() == ".md":
        if stem.lower() == "index":
            return f"{d}/" if d else "/"
        return f"{d}/{stem}/" if d else f"{stem}/"
    return staged                        # non-markdown: stays a file path

def resolve(file_rel, target):
    """Returns a replacement URL, or None to keep the original link."""
    p = urlparse(target)
    if p.scheme or p.netloc or target.startswith("#"):
        return None                                  # external / same-page anchor
    path, frag = p.path, (f"#{p.fragment}" if p.fragment else "")

    # Reconstruct this staged file's location in the source repo:
    parts = file_rel.split("/")                       # en/argus/rest/of/path.md
    lang, proj = parts[0], parts[1]
    src_root = PROJECT_MAP.get(proj)
    if not src_root:
        unresolvable.append((file_rel, target, "no repo mapping configured"))
        return None

    if parts[2:] == ["index.md"]:                     # section landing page:
        proj_root = ROOT_MAP.get(proj)                # came from the project-root
        if not proj_root:                             # README, so links resolve
            unresolvable.append((file_rel, target, "no project-root mapping"))
            return None                               # against the project root
        repo_file = posixpath.join(proj_root, "readme.md")
    else:
        repo_file = posixpath.join(src_root, lang, *parts[2:])
    repo_target = posixpath.normpath(
        posixpath.join(posixpath.dirname(repo_file), path))

    # Case A: target lives under this project's en/ or fr/ docs subtree ->
    #         map it FORWARD into staged coordinates and recompute the
    #         relative path (fixes all depth-mismatch cases, incl. links
    #         to the other language's copy of a page).
    m = re.match(rf"^{re.escape(src_root)}/(en|fr)/(.+)$", repo_target)
    if m and (Path("..") / repo_target).exists():
        staged_target = f"{m.group(1)}/{proj}/{m.group(2)}"

        # Directory of THIS page's route URL. Astro serves 'user-guide/x.md'
        # at '/user-guide/x/', so relative links must be computed from the
        # page's route directory and must point at routes, not .md files.
        cur_dir = staged_route(file_rel).rstrip("/")
        tgt = staged_route(staged_target)

        if tgt.endswith("/"):            # markdown page -> route link
            rel = posixpath.relpath(tgt.rstrip("/"), cur_dir)
            return f"{rel}/{frag}"
        rel = posixpath.relpath(tgt, cur_dir)   # asset -> file link
        return f"{rel}{frag}"

    # Case B: outside any staged subtree -> point at GitHub
    if repo_target.startswith("../"):
        unresolvable.append((file_rel, target, "escapes repo root"))
        return None
    if not (Path("..") / repo_target).exists():
        unresolvable.append((file_rel, target, "target not found in repo"))

    ext = posixpath.splitext(repo_target)[1].lower()
    abs_target = Path("..") / repo_target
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