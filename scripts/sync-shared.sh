#!/usr/bin/env bash
# Copy shared reference files into every Runlight skill that uses them.
# Edit files in shared/, then run this. CI can run it with --check.
set -euo pipefail
cd "$(dirname "$0")/.."
check=${1:-}
status=0
for skill in plugins/runlight/skills/*/; do
  name=$(basename "$skill")
  files=(runlight-mcp.md)
  case "$name" in runlight-install|runlight-goals-setup|runlight-404-fixer|runlight-link-kit) ;; *) files+=(analysis-rules.md) ;; esac
  mkdir -p "$skill/references"
  for f in "${files[@]}"; do
    if [[ "$check" == "--check" ]]; then
      cmp -s "shared/$f" "$skill/references/$f" || { echo "out of date: $skill/references/$f"; status=1; }
    else
      cp "shared/$f" "$skill/references/$f"
    fi
  done
done
exit $status
