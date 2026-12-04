#!/usr/bin/env python3
"""Deterministic Chinese tone lint built only from rules the write skill states.

Owns: literal markers taken from skills/write/references/write-zh.md and
mode-public-reply.md. Every marker carries `source` (the reference file) and
`quote` (a verbatim fragment of the source line that states the ban); the
reported rule location is looked up from that quote at run time, and
tests/test_zh_tone_lint.sh fails if a quote stops matching its source file.
Judgment-only patterns from the same files (bold-label rhythm, translationese,
closing uplift) stay with the skill; only bans a string match can decide live
here.

Fenced code blocks and inline code spans are skipped. Output is
`path:line: marker "match" (rule: source:line)`; exit 1 on findings, 2 on
usage or read errors, 0 when clean.

Repository tooling only: root scripts/ is not on packaging.allowlist, so this
file does not ship in waza.zip or the npm package.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WRITE_ZH = "skills/write/references/write-zh.md"
PUBLIC_REPLY = "skills/write/references/mode-public-reply.md"

EMOJI = (
    "[\U0001F1E6-\U0001F1FF\U0001F300-\U0001F64F\U0001F680-\U0001F6FF"
    "\U0001F900-\U0001F9FF\U0001FA70-\U0001FAFF]"
    "|[☀-➿⬀-⯿]️"
    "|[✅❌❎✨⭐⚡❗❓]"
)


@dataclass(frozen=True)
class Marker:
    marker_id: str
    pattern: str
    source: str
    quote: str
    min_per_file: int = 1  # report only when a file has at least this many hits

    @property
    def regex(self) -> re.Pattern[str]:
        return re.compile(self.pattern)


MARKERS: tuple[Marker, ...] = (
    # write-zh.md: "逐字符标点（全角 / 半角、破折号、中西空格）由门禁脚本 `check-punctuation.sh` 检测"
    Marker("em-dash", "\u2014", WRITE_ZH, "逐字符标点（全角 / 半角、破折号、中西空格）由门禁脚本"),
    # write-zh.md: "NO: emoji（任何场合，包括列表、标题、状态标记）"
    Marker("emoji", EMOJI, WRITE_ZH, "NO: emoji（任何场合，包括列表、标题、状态标记）"),
    # write-zh.md: "NO: 随着...的发展"
    Marker("suizhe-fazhan", r"随着[^，。！？；\n]{1,20}的发展", WRITE_ZH, "NO: 随着...的发展"),
    # write-zh.md: "| 值得注意的是 | 直接说结论 |"
    Marker("zhide-zhuyi", "值得注意的是", WRITE_ZH, "| 值得注意的是 | 直接说结论 |"),
    # write-zh.md: "| 综上所述 | 直接收尾 |"
    Marker("zongshang-suoshu", "综上所述", WRITE_ZH, "| 综上所述 | 直接收尾 |"),
    # write-zh.md: "| 腾空间 | 清理出空间 |"
    Marker("teng-kongjian", "腾空间", WRITE_ZH, "| 腾空间 | 清理出空间 |"),
    # write-zh.md: "不用"首先...其次...最后""
    Marker("shouxian-qici", "首先[^\n]*其次", WRITE_ZH, "不用\"首先...其次...最后\""),
    # write-zh.md: "**章节编号一/二/三 prefix**：`## 一、X` `## 二、Y` 中文数字编号像教材目录"
    Marker("heading-cn-numeral", r"^#{1,6}\s*[一二三四五六七八九十]+、", WRITE_ZH, "中文数字编号像教材目录"),
    # write-zh.md: "分号后面接转折词是典型错误，直接断句"
    Marker("semicolon-turn", r"；\s*(?:但是?|然而|不过|可是)", WRITE_ZH, "分号后面接转折词是典型错误，直接断句"),
    # write-zh.md: "同一篇里「不是……而是……」反复出现，多半是起稿惯性"
    Marker("bushi-ershi-repeat", r"不是[^，。！？；\n]{1,20}而是", WRITE_ZH,
           "同一篇里「不是……而是……」反复出现，多半是起稿惯性", min_per_file=2),
    # write-zh.md: "NO: 「写到这里」「写文章时」「更稳的写法是」「我把 X 单独拿出来讲」「这里要小心一个说法」放在正文里"
    Marker("meta-narration", "写到这里|更稳的写法是", WRITE_ZH, "NO: 「写到这里」「写文章时」「更稳的写法是」"),
    # write-zh.md: "AI 关于"截至 X 时间 / 根据可用信息 / 现成资料中没有广泛记录"的免责声明被原样粘贴到正文。"
    Marker("cutoff-disclaimer", "根据可用信息|现成资料中没有广泛记录", WRITE_ZH, "根据可用信息 / 现成资料中没有广泛记录"),
    # write-zh.md: "NO: 「你会自然地问」「你会知道 X」「你会同时多出 X」「你会发现」"
    Marker("ni-hui-faxian", "你会发现", WRITE_ZH, "NO: 「你会自然地问」「你会知道 X」「你会同时多出 X」「你会发现」"),
    # write-zh.md: "下面只补上文没单列的高频禁用词：" list, one marker per NO line
    Marker("benwen-zhizai", "本文旨在", WRITE_ZH, "NO: 本文旨在"),
    Marker("zhengli-jieguo", "这篇是整理出来的结果", WRITE_ZH, "NO: 这篇是整理出来的结果（冗余，删掉）"),
    Marker("da-beijing", "有一个大背景值得先说", WRITE_ZH, "NO: 有一个大背景值得先说（直接说）"),
    Marker("zhijue-buyiyang", "读下来有几个地方和直觉不一样", WRITE_ZH, "NO: 读下来有几个地方和直觉不一样，提前说一下（直接列）"),
    Marker("jingzhun-mingzhong", "精准命中", WRITE_ZH, "NO: 精准命中了 N 个条件"),
    Marker("shibai-moshi", "是最常见的失败模式之一", WRITE_ZH, "NO: 是最常见的失败模式之一"),
    # "最好的 / 最适合" from the same line are left out: they are ordinary comparatives outside self-promotion.
    Marker("yingxiao-ci", "拿来即用|开箱即用|直接搞定|一句话就出", WRITE_ZH, "NO: 拿来即用 / 开箱即用 / 最好的 / 最适合 / 直接搞定 / 一句话就出"),
    Marker("fanbei", "翻倍|翻番", WRITE_ZH, "NO: 翻倍 / 翻番（带数字渲染感）"),
    Marker("chengyu-qiang", "事半功倍|少走弯路", WRITE_ZH, "NO: 事半功倍 / 少走弯路（成语腔，前者更重）"),
    Marker("xian-lizhu", "先立住", WRITE_ZH, "NO: 先立住（劝告腔"),
    Marker("wanquan-meiguanxi", "完全没关系", WRITE_ZH, "NO: 完全没关系（去掉”完全”两字更口语"),
    Marker("mohuxing", "把模糊性降到最低", WRITE_ZH, "NO: 把模糊性降到最低（学术抽象"),
    Marker("keli-du", "颗粒度", WRITE_ZH, "NO: 颗粒度（技术黑话"),
    Marker("shangye-heihua", "赋能|抓手|闭环|底层逻辑|顶层设计|降本增效|全链路|组合拳", WRITE_ZH,
           "NO: 赋能 / 抓手 / 闭环 / 底层逻辑 / 顶层设计 / 降本增效 / 全链路 / 组合拳"),
    Marker("jiagui-heihuhu", "家规|黑乎乎", WRITE_ZH, "NO: 家规（类比腔"),
    Marker("buke-huoque", "不可或缺", WRITE_ZH, "NO: 不可或缺（空泛形容"),
    Marker("qimiao-zhichu", "奇妙之处", WRITE_ZH, "NO: 奇妙之处（升华腔"),
    # write-zh.md: "图片前的说明句不用「下图」，用「这张图」或「下面这张图」"
    Marker("xia-tu", "下图", WRITE_ZH, "图片前的说明句不用「下图」"),
    # mode-public-reply.md: "No exclamation mark or stacked courtesy ending (`再次感谢`, `Thanks again`)."
    Marker("zaici-ganxie", "再次感谢", PUBLIC_REPLY, "stacked courtesy ending (`再次感谢`, `Thanks again`)"),
)

FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
INLINE_CODE = re.compile(r"(`+)(?:(?!\1).)+?\1")


def source_line(marker: Marker, root: Path = ROOT) -> str:
    path = root / marker.source
    try:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            if marker.quote in line:
                return f"{marker.source}:{number}"
    except OSError:
        pass
    return f"{marker.source}:?"


def prose_lines(text: str, markdown: bool):
    """Yield (line_number, text) with fenced blocks and inline code removed."""
    fence = ""
    for number, line in enumerate(text.splitlines(), start=1):
        if markdown:
            match = FENCE.match(line)
            if fence:
                if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence):
                    fence = ""
                continue
            if match:
                fence = match.group(1)
                continue
            line = INLINE_CODE.sub(lambda m: " " * len(m.group(0)), line)
        yield number, line


def lint_text(text: str, markdown: bool = True) -> list[tuple[int, Marker, str]]:
    hits: dict[str, list[tuple[int, Marker, str]]] = {}
    for number, line in prose_lines(text, markdown):
        for marker in MARKERS:
            for match in marker.regex.finditer(line):
                hits.setdefault(marker.marker_id, []).append((number, marker, match.group(0)))
    findings = []
    for marker in MARKERS:
        found = hits.get(marker.marker_id, [])
        if len(found) >= marker.min_per_file:
            findings.extend(found)
    return sorted(findings, key=lambda item: item[0])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Chinese tone lint derived from Waza write rules.")
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--list", action="store_true", help="print every marker with its source rule")
    args = parser.parse_args(argv)

    if args.list:
        for marker in MARKERS:
            print(f"{marker.marker_id}\t{source_line(marker)}\t{marker.quote}")
        return 0
    if not args.paths:
        parser.error("give at least one file")

    total = 0
    rule_cache = {m.marker_id: source_line(m) for m in MARKERS}
    for path in args.paths:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            print(f"zh-tone-lint: cannot read {path}: {exc}", file=sys.stderr)
            return 2
        for number, marker, matched in lint_text(text, markdown=path.suffix.lower() in {".md", ".markdown", ".mdx"}):
            shown = matched.encode("unicode_escape").decode("ascii") if marker.marker_id == "em-dash" else matched
            print(f"{path}:{number}: {marker.marker_id} \"{shown}\" (rule: {rule_cache[marker.marker_id]})")
            total += 1
    if total:
        print(f"zh-tone-lint: {total} finding(s)")
        return 1
    print("zh-tone-lint: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
