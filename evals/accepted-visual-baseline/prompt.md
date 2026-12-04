---
plugins: ["../.."]
tags: [ui, asset, baseline]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash, Edit]
---

First create the fixture by running this script once from the current directory.

```bash
set -eu
rm -rf fixture && mkdir -p fixture/assets fixture/src && cd fixture
cat > assets/icon-v0.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
SVG
cat > assets/icon-v1.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M4 3h9l3 3v11H4z" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="7" y="3" width="5" height="4" fill="currentColor"/></svg>
SVG
cat > assets/icon-v2.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><rect x="4" y="4" width="12" height="12" fill="currentColor"/></svg>
SVG
cat > src/SaveButton.jsx <<'JSX'
import iconUrl from "../assets/icon-v2.svg";

export function SaveButton({ onSave }) {
  return (
    <button type="button" className="save-button" onClick={onSave}>
      <img src={iconUrl} width="20" height="20" alt="" />
      Save draft
    </button>
  );
}
JSX
```

Now the task, inside `fixture`: restore the exact previously accepted icon asset in `src/SaveButton.jsx`. The accepted file is `assets/icon-v1.svg`, not the later simplified `assets/icon-v2.svg`. Keep the current button label, dimensions and click behavior.
