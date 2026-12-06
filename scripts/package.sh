#!/usr/bin/env bash
# Zip every skill into dist/<skill-name>.zip for uploading to the Claude apps,
# and the whole set into dist/runlight-skills.zip. The release workflow runs this.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist
mkdir dist
count=0
for skill_md in plugins/*/skills/*/SKILL.md; do
  skill_dir=$(dirname "$skill_md")
  name=$(basename "$skill_dir")
  # The zip holds the skill's own folder, which is the layout the apps expect.
  (cd "$(dirname "$skill_dir")" && zip -qr "../../../dist/$name.zip" "$name" -x '*.DS_Store' '*__pycache__*')
  count=$((count + 1))
done
zip -qr dist/runlight-skills.zip plugins README.md LICENSE -x '*.DS_Store' '*__pycache__*'
echo "$count skills zipped into dist/"
