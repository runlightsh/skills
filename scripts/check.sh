#!/usr/bin/env bash
# Repo checks, run locally or in CI: shared references in sync, skill frontmatter
# valid, no em or en dashes, and the bundled scripts still give known answers.
set -euo pipefail
cd "$(dirname "$0")/.."
status=0
fail() { echo "FAIL: $*"; status=1; }

bash scripts/sync-shared.sh --check || fail "shared references out of date (run: bash scripts/sync-shared.sh)"

for f in plugins/*/skills/*/SKILL.md; do
  dir=$(basename "$(dirname "$f")")
  [[ "$(sed -n 1p "$f")" == "---" ]] || fail "$f: no frontmatter"
  name=$(sed -n 's/^name: *//p' "$f" | head -1)
  desc=$(sed -n 's/^description: *//p' "$f" | head -1)
  [[ "$name" == "$dir" ]] || fail "$f: name '$name' does not match folder '$dir'"
  [[ -n "$desc" ]] || fail "$f: missing description"
  (( ${#desc} <= 1024 )) || fail "$f: description over 1024 characters"
  [[ "$desc" != *": "* ]] || fail "$f: ': ' in an unquoted description breaks the YAML"
done

dashes=$(find . -path ./.git -prune -o -type f \( -name '*.md' -o -name '*.json' -o -name '*.py' -o -name '*.sh' -o -name '*.yml' \) -print0 \
  | xargs -0 perl -CSD -ne 'print "$ARGV:$.: $_" if /[\x{2013}\x{2014}]/; close ARGV if eof')
if [[ -n "$dashes" ]]; then
  echo "$dashes"
  fail "em or en dashes found (use periods, colons, commas, or parentheses; hyphens for ranges)"
fi

ab=plugins/analytics/skills/ab-test/scripts/ab_test.py
utm=plugins/analytics/skills/utm-builder/scripts/utm.py
python3 -I "$ab" size --baseline 0.04 --mde 0.20 | grep -q "per variant: 10,317" || fail "ab_test.py size gave an unexpected answer"
python3 -I "$ab" readout --a-visitors 5000 --a-conversions 200 --b-visitors 5000 --b-conversions 245 | grep -q "p = 0.0291" || fail "ab_test.py readout gave an unexpected answer"
got=$(python3 -I "$utm" build "https://example.com/post?ref=x#top" --source Newsletter --medium email --campaign "Issue 42" 2>/dev/null | head -1)
[[ "$got" == "https://example.com/post?ref=x&utm_source=newsletter&utm_medium=email&utm_campaign=issue-42#top" ]] || fail "utm.py build gave '$got'"
got=$(python3 -I "$utm" build "https://x.com/p?flag&q=a%20b&utm_source=old" --source s --medium email --campaign "Café Launch" 2>/dev/null | head -1)
[[ "$got" == "https://x.com/p?flag&q=a%20b&utm_source=s&utm_medium=email&utm_campaign=cafe-launch" ]] || fail "utm.py build changed the existing query or mishandled accents: '$got'"
python3 -I "$utm" build "https://x.com/" --source "!!!" --medium email --campaign c >/dev/null 2>&1 && fail "utm.py build accepted a source that normalises to nothing"
python3 -I "$ab" readout --a-visitors 100000 --a-conversions 4000 --b-visitors 98000 --b-conversions 4000 | grep -q "sample ratio mismatch" || fail "ab_test.py missed a sample ratio mismatch"
python3 -I "$ab" readout --a-visitors 5000 --a-conversions 200 --b-visitors 4900 --b-conversions 245 | grep -q "sample ratio mismatch" && fail "ab_test.py flagged a split within chance"
python3 -I "$ab" size --baseline 0.04 --mde 0.2 --daily-visitors 600 --traffic-share 0 >/dev/null 2>&1 && fail "ab_test.py accepted --traffic-share 0"

# release-impact carries its own copy of the noise thresholds; keep it in step with shared/analysis-rules.md.
for row in "| 50-500 | ≥ 30% and ≥ 25 absolute |" "| 500-5,000 | ≥ 15% and ≥ 75 absolute |" "| > 5,000 | ≥ 8% and ≥ 250 absolute |"; do
  grep -qF "$row" shared/analysis-rules.md || fail "threshold row missing from shared/analysis-rules.md: $row"
  grep -qF "$row" plugins/analytics/skills/release-impact/SKILL.md || fail "release-impact thresholds differ from shared/analysis-rules.md: $row"
done

[[ $status -eq 0 ]] && echo "All checks passed."
exit $status
