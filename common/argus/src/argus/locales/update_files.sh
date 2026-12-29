#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git rev-parse --show-toplevel)"

exec bash "$REPO_ROOT/common/jive_i18n/scripts/update_files.sh" "$SCRIPT_DIR"
