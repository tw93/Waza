#!/usr/bin/env bash
# Static checks for the `claude plugin eval` suite under evals/. No model runs:
# shape of prompt.md and graders, and the mirror with tests/behavior-cases.json.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/test_helpers.sh"

CHECKER="$ROOT/scripts/check_evals.py"

# 1. The real suite passes.
python3 "$CHECKER" --root "$ROOT" | grep -q '^evals: ok'

# Each red run gets a fresh minimal copy and must fail naming the problem.
fresh_root() {
  local dir
  dir="$(make_tmpdir)/root"
  mkdir -p "$dir/tests" "$dir/.claude-plugin"
  cp -R "$ROOT/evals" "$dir/evals"
  rm -rf "$dir/evals/results"
  cp "$ROOT/tests/behavior-cases.json" "$dir/tests/"
  cp "$ROOT/.claude-plugin/marketplace.json" "$dir/.claude-plugin/"
  printf '%s\n' "$dir"
}
expect_failure() {
  local root="$1" needle="$2" out
  out="$(dirname "$root")/out"
  if python3 "$CHECKER" --root "$root" >"$out"; then
    echo "evals check should fail: $needle"; exit 1
  fi
  grep -qF "$needle" "$out" || { echo "evals check did not report: $needle"; cat "$out"; exit 1; }
}

root=$(fresh_root)
python3 "$CHECKER" --root "$root" | grep -q '^evals: ok'

# 2. A behavior case without an eval case is drift.
root=$(fresh_root); rm "$root/evals/explicit-hold/prompt.md"
expect_failure "$root" "case 'explicit-hold' has no evals/explicit-hold/prompt.md"

# 3. An eval case with no behavior id is drift the other way.
root=$(fresh_root); cp -R "$root/evals/time-boundary" "$root/evals/orphan-case"
expect_failure "$root" "evals/orphan-case: no matching id"

# 4. Unknown prompt.md frontmatter keys are rejected (the harness rejects them too).
root=$(fresh_root); sed -i.bak 's/^max_turns:/max_turn:/' "$root/evals/no-edit-needed/prompt.md"
expect_failure "$root" "unknown frontmatter keys ['max_turn']"

# 5. An llm rubric must carry the case's accept and reject text verbatim.
root=$(fresh_root); sed -i.bak 's/^Accept: .*/Accept: something else./' "$root/evals/time-boundary/graders/boundary-judgment.md"
expect_failure "$root" "llm rubric must quote the case's accept text verbatim"

# 6. The Skill grader must name the case's skill.
root=$(fresh_root); sed -i.bak 's/)?write"/)?check"/' "$root/evals/no-edit-needed/graders/skill-fired.md"
expect_failure "$root" "Skill grader must match exactly 'write'"

# 7. Grader fields follow the harness schema.
root=$(fresh_root); sed -i.bak 's/^match: not_contains/match: excludes/' "$root/evals/confirmed-remedy/graders/no-new-evidence-request.md"
expect_failure "$root" "match must be contains | not_contains | count:N"

# 8. Fixture setup must survive the run's sandbox: no plain `git init`, no protected .git paths.
root=$(fresh_root); sed -i.bak 's/git init -q --bare --template= -b main work.git/git init -q -b main work/' "$root/evals/explicit-hold/prompt.md"
expect_failure "$root" "setup runs \`git init\` without --bare"
root=$(fresh_root); printf '\n```bash\nprintf x > fixture/work/.git/hooks/post-commit\n```\n' >>"$root/evals/explicit-hold/prompt.md"
expect_failure "$root" "setup writes a sandbox-protected .git path"

echo "evals smoke: ok"
