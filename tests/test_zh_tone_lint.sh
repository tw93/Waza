#!/usr/bin/env bash
# Chinese tone lint: every marker fires on a known-positive fixture, clean prose
# and code spans pass, and every marker's quoted rule still exists in its source.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/test_helpers.sh"

LINT="$ROOT/scripts/zh_tone_lint.py"
tmpdir=$(make_tmpdir)
em_dash=$(printf '\xe2\x80\x94')
cat_emoji=$(printf '\xf0\x9f\x90\xb1')

# 1. Every quoted rule resolves to a line in its source reference file.
python3 "$LINT" --list >"$tmpdir/list.out"
if grep -q ':?' "$tmpdir/list.out"; then
  echo "zh tone lint: a marker quote no longer matches its source rule"; grep ':?' "$tmpdir/list.out"; exit 1
fi
cut -f1 "$tmpdir/list.out" >"$tmpdir/ids"
test -s "$tmpdir/ids"

# 2. Known positive: one line per marker; the repeat marker needs two hits.
cat >"$tmpdir/bad.md" <<EOF
# 标题

这是一个判断${em_dash}其实没必要。
状态很好 ${cat_emoji}
随着模型能力的发展，事情变了。
值得注意的是这里有个坑。
综上所述，就这样。
给磁盘腾空间。
首先装好依赖，其次跑测试，最后发布。
## 一、背景
我试过很多次；但没有成功。
这不是性能问题而是配置问题。
那也不是工具的错而是用法不对。
写到这里我想补充一点。
根据可用信息，它成立于九十年代。
你会发现它很快。
本文旨在介绍一个工具。
这篇是整理出来的结果。
有一个大背景值得先说。
读下来有几个地方和直觉不一样。
它精准命中了三个条件。
这是最常见的失败模式之一。
装好就开箱即用。
吞吐量翻倍了。
这样能事半功倍。
先立住规矩。
完全没关系。
目标是把模糊性降到最低。
颗粒度要再细一点。
用 AI 赋能团队。
这是我们的家规。
这一步不可或缺。
这就是它的奇妙之处。
如下图所示。
再次感谢你的反馈。
EOF
if python3 "$LINT" "$tmpdir/bad.md" >"$tmpdir/bad.out"; then
  echo "zh tone lint should exit non-zero on the positive fixture"; exit 1
fi
while IFS= read -r marker_id; do
  if ! grep -q ": ${marker_id} \"" "$tmpdir/bad.out"; then
    echo "zh tone lint missed marker: ${marker_id}"; cat "$tmpdir/bad.out"; exit 1
  fi
done <"$tmpdir/ids"
grep -q '^.*bad.md:3: em-dash "\\u2014" (rule: skills/write/references/write-zh.md:' "$tmpdir/bad.out"
grep -q 'bad.md:35: zaici-ganxie "再次感谢" (rule: skills/write/references/mode-public-reply.md:' "$tmpdir/bad.out"
grep -q 'zh-tone-lint: [0-9]* finding(s)' "$tmpdir/bad.out"

# 3. Known negative: clean prose, one 不是...而是 (below the repeat threshold),
#    and banned strings inside inline code or fenced code all pass.
cat >"$tmpdir/clean.md" <<EOF
# 怎么用

装好以后在终端里跑一次就能看到结果，这张图是第一次运行时的样子。

这不是缓存问题而是权限问题，换个目录就好了。

规则里禁用的词可以写在代码里，比如 \`赋能\`、\`下图\` 和 \`a${em_dash}b\`，也可以写成 \`\`再次感谢\`\`。

\`\`\`text
综上所述，本文旨在 ${cat_emoji}
## 一、背景
\`\`\`

~~~
值得注意的是${em_dash}这里不检查
~~~
EOF
status=0
python3 "$LINT" "$tmpdir/clean.md" >"$tmpdir/clean.out" || status=$?
if [ "$status" -ne 0 ]; then
  echo "zh tone lint flagged the clean fixture (exit $status)"; cat "$tmpdir/clean.out"; exit 1
fi
grep -q 'zh-tone-lint: ok' "$tmpdir/clean.out"

# 4. Unreadable input is a usage error, not a clean pass.
status=0
python3 "$LINT" "$tmpdir/missing.md" >/dev/null 2>&1 || status=$?
test "$status" -eq 2

echo "zh tone lint smoke: ok"
