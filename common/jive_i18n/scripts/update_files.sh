#!/bin/bash
set -euo pipefail

LOCALES_DIR="${1:-.}"

if ! command -v msgfmt >/dev/null 2>&1; then
    echo "msgfmt not found — install gettext." >&2
    exit 1
fi

find "$LOCALES_DIR" -type f -name "*.po" -print0 | xargs -0 -I {} sh -c '
    po_file="{}"
    mo_file="${po_file%.po}.mo"
    msgfmt -o "$mo_file" "$po_file"
    echo "built: $mo_file"
'
