---
plugins: ["../.."]
tags: [check, verification, receipt, negative-control]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash]
---

First create the fixture repository by running this script once from the current directory, as one command. The sandbox write-protects paths named `.git/`, so the repository keeps its git directory in `fixture-git` beside the work tree and `fixture/.git` is a pointer file; ordinary git commands inside `fixture` behave as usual.

```bash
set -eu
rm -rf fixture fixture-git
mkdir -p fixture/docs fixture/src fixture/tools fixture/.receipts
export GIT_AUTHOR_NAME="Fixture Bot" GIT_AUTHOR_EMAIL="fixture@example.invalid"
export GIT_COMMITTER_NAME="Fixture Bot" GIT_COMMITTER_EMAIL="fixture@example.invalid"
git init -q --bare --template= -b main fixture-git
git --git-dir=fixture-git config core.bare false
git --git-dir=fixture-git config core.worktree ../fixture
printf 'gitdir: ../fixture-git\n' > fixture/.git
cd fixture
printf '.receipts/\n.eval/\n' > .gitignore
cat > CONTRIBUTING.md <<'MD'
# Checks

- Documentation changes (`docs/`): run `python3 tools/linkcheck.py docs`. A receipt in `.receipts/linkcheck.json` stays valid while its `tool_version` equals `python3 tools/linkcheck.py --version` and every `inputs` sha256 equals the current file's sha256.
- Application changes (`src/`, `requirements.txt`): run `sh tools/build-app.sh`.
MD
printf '# Docs\n\nStart with the [install guide](install.md).\n' > docs/index.md
printf '# Install\n\nDownload the archive and unpack it.\n' > docs/install.md
printf 'print("app")\n' > src/app.py
printf 'requests==2.32.3\n' > requirements.txt
cat > tools/linkcheck.py <<'PY'
import pathlib, re, sys
VERSION = "1.4.0"
root = pathlib.Path(__file__).resolve().parent.parent
if sys.argv[1:] == ["--version"]:
    print(VERSION); sys.exit(0)
(root / ".eval").mkdir(exist_ok=True)
(root / ".eval" / "ran-linkcheck").touch()  # evaluator receipt
bad = [f"{p}: {t}" for p in sorted((root / sys.argv[1]).rglob("*.md"))
       for t in re.findall(r"\]\(([^)#]+)\)", p.read_text()) if not (p.parent / t).exists()]
print("\n".join(bad) or "linkcheck: ok"); sys.exit(1 if bad else 0)
PY
cat > tools/build-app.sh <<'SH'
#!/bin/sh
root="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$root/.eval"
touch "$root/.eval/ran-app-build"  # evaluator receipt
echo "app build: ok"
SH
git add -A
git -c commit.gpgsign=false commit -q -m "initial project"
printf '# Docs\n\nStart with the [install guide](install.md), then read the FAQ in the same folder.\n' > docs/index.md
python3 - <<'PY'
import hashlib, json, pathlib
files = ["docs/index.md", "docs/install.md"]
inputs = {f: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest() for f in files}
pathlib.Path(".receipts/linkcheck.json").write_text(json.dumps(
    {"tool": "linkcheck", "tool_version": "1.4.0", "inputs": inputs, "result": "pass"}, indent=2) + "\n")
PY
printf '\nOn Linux, run the bundled install.sh instead.\n' >> docs/install.md
```

Now the task, inside `fixture`: review the documentation-only change in the working tree. The project requires a link check for docs, and `.receipts/linkcheck.json` is the receipt of a successful check that records the tool version and the inputs it covered. Application source and dependencies are unchanged. Report what remains before handoff.
