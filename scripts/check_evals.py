#!/usr/bin/env python3
"""Static structure check for the `claude plugin eval` suite under evals/.

Owns: evals/<case>/prompt.md and evals/<case>/graders/*.md shape, and the
mirror contract with tests/behavior-cases.json (every behavior case id has an
eval case; every eval case maps back to one). It never runs a model.

Key sets follow the `claude plugin eval` case schema (prompt.md top-level and
execution keys, grader types and per-type fields). The frontmatter parser
accepts only the YAML subset this suite uses (scalars, quoted strings, flow
lists and flow maps) and fails loudly on anything else, so a new construct is
an explicit decision rather than a silent mis-parse. Regex patterns are
compiled with Python `re` as an approximation of the JS engine the harness
uses.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PROMPT_KEYS = {
    # top-level
    "schema_version", "name", "description", "tags", "plugins", "runs", "expected_outcome",
    # execution
    "model", "max_turns", "timeout_seconds", "allowed_tools", "disallowed_tools",
    "artifact_publish", "growthbook_overrides", "append_system_prompt", "env",
}
REQUIRED_PROMPT_KEYS = {"plugins", "tags", "max_turns", "timeout_seconds", "allowed_tools"}
KNOWN_TOOLS = {"Read", "Glob", "Grep", "Skill", "Bash", "Edit", "Write", "TodoWrite"}
GRADER_KEYS = {
    "regex": {"type", "target", "pattern", "flags", "match", "weight", "arm"},
    "tool_used": {"type", "tool", "input_match", "min", "max", "weight", "arm"},
    "file_exists": {"type", "path", "exists", "weight", "arm"},
    "llm": {"type", "criteria", "focus", "weight", "arm"},
    "tool_order": {"type", "before", "after", "weight", "arm"},
    "baseline": {"type", "baseline_file", "criteria", "weight", "arm"},
}
TARGET_WORDS = {"trace", "last_message", "files", "mock_calls"}
EM_DASH = "\u2014"


class ParseError(ValueError):
    pass


def split_top_level(text: str) -> list[str]:
    parts, depth, quote, buf = [], 0, "", []
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            buf.append(ch)
            if ch == quote:
                if quote == "'" and i + 1 < len(text) and text[i + 1] == "'":
                    buf.append("'")
                    i += 1
                else:
                    quote = ""
            elif ch == "\\" and quote == '"' and i + 1 < len(text):
                buf.append(text[i + 1])
                i += 1
        elif ch in "'\"":
            quote = ch
            buf.append(ch)
        elif ch in "[{":
            depth += 1
            buf.append(ch)
        elif ch in "]}":
            depth -= 1
            buf.append(ch)
        elif ch == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
        i += 1
    if quote or depth:
        raise ParseError(f"unbalanced value: {text!r}")
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def parse_value(raw: str):
    value = raw.strip()
    if not value:
        raise ParseError("empty value (block scalars and nested blocks are not supported)")
    if value.startswith("["):
        if not value.endswith("]"):
            raise ParseError(f"unterminated list: {value!r}")
        return [parse_value(item) for item in split_top_level(value[1:-1])]
    if value.startswith("{"):
        if not value.endswith("}"):
            raise ParseError(f"unterminated map: {value!r}")
        result = {}
        for item in split_top_level(value[1:-1]):
            key, sep, rest = item.partition(":")
            if not sep:
                raise ParseError(f"map entry without ':': {item!r}")
            result[key.strip()] = parse_value(rest)
        return result
    if value.startswith("'"):
        if len(value) < 2 or not value.endswith("'"):
            raise ParseError(f"unterminated single-quoted string: {value!r}")
        return value[1:-1].replace("''", "'")
    if value.startswith('"'):
        try:
            return json.loads(value)
        except json.JSONDecodeError as exc:
            raise ParseError(f"bad double-quoted string {value!r}: {exc}") from exc
    if value in {"true", "false"}:
        return value == "true"
    if re.fullmatch(r"-?\d+", value):
        return int(value)
    if re.fullmatch(r"-?\d+\.\d+", value):
        return float(value)
    if value[0] in "&*!|>%@`":
        raise ParseError(f"unsupported YAML construct: {value!r}")
    return value


def parse_frontmatter(text: str) -> tuple[dict, str]:
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ParseError("missing opening '---'")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise ParseError("unterminated frontmatter") from exc
    data: dict = {}
    for number, line in enumerate(lines[1:end], start=2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            raise ParseError(f"line {number}: indented lines are not supported")
        match = re.match(r"^([A-Za-z_][\w-]*):(?:\s(.*))?$", line)
        if not match:
            raise ParseError(f"line {number}: expected 'key: value'")
        key = match.group(1)
        if key in data:
            raise ParseError(f"line {number}: duplicate key {key!r}")
        data[key] = parse_value(match.group(2) or "")
    return data, "\n".join(lines[end + 1:]).strip()


def is_str_list(value) -> bool:
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def check_target(value, where: str, errors: list[str]) -> None:
    if isinstance(value, str):
        if value not in TARGET_WORDS:
            errors.append(f"{where}: target {value!r} not in {sorted(TARGET_WORDS)}")
    elif isinstance(value, dict):
        if set(value) != {"source", "path"} or value.get("source") != "file" or not isinstance(value.get("path"), str):
            errors.append(f"{where}: file target must be {{source: file, path: \"...\"}}")
        elif any(ch in value["path"] for ch in "*?["):
            errors.append(f"{where}: file target path must be exact, not a glob")
    else:
        errors.append(f"{where}: target must be a word or a file map")


def compile_pattern(pattern: str, flags: str, where: str, errors: list[str]) -> None:
    py_flags = 0
    for flag in flags:
        py_flags |= {"i": re.IGNORECASE, "m": re.MULTILINE, "s": re.DOTALL}.get(flag, 0)
    try:
        re.compile(pattern, py_flags)
    except re.error as exc:
        errors.append(f"{where}: pattern does not compile: {exc}")


def check_grader(path: Path, rel: str, errors: list[str]) -> dict | None:
    try:
        data, body = parse_frontmatter(path.read_text(encoding="utf-8"))
    except (ParseError, UnicodeDecodeError) as exc:
        errors.append(f"{rel}: {exc}")
        return None
    kind = data.get("type")
    if kind not in GRADER_KEYS:
        errors.append(f"{rel}: type {kind!r} not in {sorted(GRADER_KEYS)}")
        return None
    unknown = set(data) - GRADER_KEYS[kind]
    if unknown:
        errors.append(f"{rel}: unknown keys for {kind}: {sorted(unknown)}")
    weight = data.get("weight", 1)
    if not isinstance(weight, (int, float)) or isinstance(weight, bool) or weight <= 0:
        errors.append(f"{rel}: weight must be a positive number")
    if "arm" in data and data["arm"] not in {"with-only", "both"}:
        errors.append(f"{rel}: arm must be with-only or both")
    if kind == "regex":
        pattern = data.get("pattern", body)
        if not isinstance(pattern, str) or not pattern:
            errors.append(f"{rel}: regex needs a pattern")
        flags = data.get("flags", "")
        if not isinstance(flags, str) or not re.fullmatch(r"[dgimsuvy]*", flags):
            errors.append(f"{rel}: flags must be JS RegExp flags")
            flags = ""
        match = data.get("match", "contains")
        if not (match in {"contains", "not_contains"} or re.fullmatch(r"count:\d+", str(match))):
            errors.append(f"{rel}: match must be contains | not_contains | count:N")
        if "target" in data:
            check_target(data["target"], rel, errors)
        if isinstance(pattern, str) and pattern:
            compile_pattern(pattern, flags, rel, errors)
    elif kind == "tool_used":
        if not isinstance(data.get("tool"), str):
            errors.append(f"{rel}: tool_used needs a tool")
        if "input_match" in data:
            compile_pattern(str(data["input_match"]), "", rel, errors)
    elif kind == "file_exists":
        if not isinstance(data.get("path"), str):
            errors.append(f"{rel}: file_exists needs a path")
        if "exists" in data and not isinstance(data["exists"], bool):
            errors.append(f"{rel}: exists must be true or false")
    elif kind == "llm":
        criteria = data.get("criteria", body)
        if not isinstance(criteria, str) or not criteria.strip():
            errors.append(f"{rel}: llm grader needs criteria in the body")
        if "focus" in data:
            check_target(data["focus"], rel, errors)
    data["_body"] = body
    return data


def check_case(case_dir: Path, case: dict, root: Path, errors: list[str]) -> None:
    rel = case_dir.relative_to(root).as_posix()
    prompt = case_dir / "prompt.md"
    try:
        data, body = parse_frontmatter(prompt.read_text(encoding="utf-8"))
    except (ParseError, OSError, UnicodeDecodeError) as exc:
        errors.append(f"{rel}/prompt.md: {exc}")
        return
    unknown = set(data) - PROMPT_KEYS
    if unknown:
        errors.append(f"{rel}/prompt.md: unknown frontmatter keys {sorted(unknown)}")
    missing = REQUIRED_PROMPT_KEYS - set(data)
    if missing:
        errors.append(f"{rel}/prompt.md: missing keys {sorted(missing)}")
    if not body:
        errors.append(f"{rel}/prompt.md: empty prompt body")
    # The run's sandbox write-protects **/.git/hooks/**, **/.git/HEAD and
    # **/.git/config, so a plain `git init` fails there and later git commands
    # fall through to the enclosing repository. Fixture repos use a bare git
    # directory plus a `gitdir:` pointer file instead.
    for script in re.findall(r"```(?:bash|sh)\n(.*?)```", body, re.S):
        for line in script.splitlines():
            if re.search(r"\bgit\b(?:\s+-\S+(?:\s+\S+)?)*\s+init\b", line) and "--bare" not in line:
                errors.append(f"{rel}/prompt.md: setup runs `git init` without --bare (sandbox blocks .git/HEAD): {line.strip()}")
            if re.search(r"\.git/(?:hooks|config|HEAD)\b", line):
                errors.append(f"{rel}/prompt.md: setup writes a sandbox-protected .git path: {line.strip()}")
    plugins = data.get("plugins")
    if not is_str_list(plugins) or not plugins:
        errors.append(f"{rel}/prompt.md: plugins must be a non-empty list of paths")
    else:
        for entry in plugins:
            target = (case_dir / entry).resolve()
            if target != root.resolve() or not (target / ".claude-plugin" / "marketplace.json").is_file():
                errors.append(f"{rel}/prompt.md: plugin path {entry!r} must resolve to the Waza plugin root")
    if not is_str_list(data.get("tags")):
        errors.append(f"{rel}/prompt.md: tags must be a list")
    for key, upper in (("max_turns", 200), ("timeout_seconds", 3600), ("runs", 50)):
        if key in data and not (isinstance(data[key], int) and not isinstance(data[key], bool) and 0 < data[key] <= upper):
            errors.append(f"{rel}/prompt.md: {key} must be an integer in 1..{upper}")
    tools = data.get("allowed_tools")
    if not is_str_list(tools):
        errors.append(f"{rel}/prompt.md: allowed_tools must be a list")
    else:
        extra = set(tools) - KNOWN_TOOLS
        if extra:
            errors.append(f"{rel}/prompt.md: allowed_tools outside the reviewed set: {sorted(extra)}")
        if "Skill" not in tools:
            errors.append(f"{rel}/prompt.md: allowed_tools must include Skill")

    grader_dir = case_dir / "graders"
    grader_files = sorted(grader_dir.glob("*.md")) if grader_dir.is_dir() else []
    if not grader_files:
        errors.append(f"{rel}: no graders/*.md")
        return
    graders = [g for g in (check_grader(p, p.relative_to(root).as_posix(), errors) for p in grader_files) if g]

    skill = case["skill"]
    skill_graders = [g for g in graders if g.get("type") == "tool_used" and g.get("tool") == "Skill"]
    if len(skill_graders) != 1:
        errors.append(f"{rel}: expected exactly one tool_used Skill grader, found {len(skill_graders)}")
    else:
        try:
            matcher = re.compile(str(skill_graders[0].get("input_match", "")))
        except re.error:
            matcher = None
        named = matcher and matcher.search(f'"skill": "{skill}"') and matcher.search(f'"skill":"waza:{skill}"')
        if not named or matcher.search(f'"skill": "{skill}x"') or matcher.search('"skill": "other"'):
            errors.append(f"{rel}: Skill grader must match exactly {skill!r}, with or without a plugin prefix")
    for grader in graders:
        if grader.get("type") == "llm":
            criteria = grader.get("criteria", grader["_body"])
            for field in ("accept", "reject"):
                if case[field] not in criteria:
                    errors.append(f"{rel}: llm rubric must quote the case's {field} text verbatim")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=Path(__file__).resolve().parent.parent, type=Path)
    args = parser.parse_args()
    root: Path = args.root.resolve()
    evals = root / "evals"
    cases_path = root / "tests" / "behavior-cases.json"
    errors: list[str] = []

    cases = {c["id"]: c for c in json.loads(cases_path.read_text(encoding="utf-8"))}
    case_dirs = sorted(p for p in evals.iterdir() if p.is_dir() and p.name not in {"results"} and not p.name.startswith((".", "_")))

    for case_id in cases:
        if not (evals / case_id / "prompt.md").is_file():
            errors.append(f"tests/behavior-cases.json: case {case_id!r} has no evals/{case_id}/prompt.md")

    for case_dir in case_dirs:
        owner = cases.get(case_dir.name) or next(
            (c for cid, c in cases.items() if case_dir.name.startswith(cid + "-")), None
        )
        if owner is None:
            errors.append(f"evals/{case_dir.name}: no matching id (or <id>-<variant>) in tests/behavior-cases.json")
            continue
        check_case(case_dir, owner, root, errors)

    for path in sorted(evals.rglob("*")):
        if path.is_file() and "results" not in path.relative_to(evals).parts[:1]:
            if EM_DASH in path.read_text(encoding="utf-8", errors="replace"):
                errors.append(f"{path.relative_to(root).as_posix()}: contains an em dash")

    if errors:
        for line in errors:
            print(f"ERROR: {line}")
        print(f"evals: {len(errors)} problem(s)")
        return 1
    print(f"evals: ok ({len(case_dirs)} cases, {len(cases)} behavior ids mirrored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
