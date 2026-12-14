#!/usr/bin/env python3
"""Mechanical pre-check for Chinese fiction text (stdlib only, optional helper).
Flags AI-flavored phrases, banned/abandoned terms, uniform rhythm. Judgement stays with the model/author.
Usage: python lint_text.py draft.txt [--ban "词1,词2"] [--ban-file bans.txt]
"""
import re, sys, argparse, statistics, pathlib

AI_PHRASES = [
    "与此同时", "值得注意的是", "不仅如此", "总而言之", "综上所述", "不由得", "不禁", "仿佛在诉说",
    "眼神复杂", "莫名的情绪", "恐怖如斯", "心中涌起", "内心深处", "时间仿佛静止", "命运的齿轮",
    "这一刻", "他知道，", "她知道，", "夜幕降临", "嘴角微微上扬", "倒吸一口凉气", "全场震惊",
    "突然一道声音", "这就是", "也许这就是", "终将", "未完待续",
]
EMO_LABEL = re.compile(r"(感到|感觉到|涌起|涌上心头)[^，。]{0,4}(愤怒|悲伤|恐惧|喜悦|绝望|不安|孤独)")
SENT_SPLIT = re.compile(r"(?<=[。！？!?…])")

def load_bans(args):
    bans = []
    if args.ban:
        bans += [b.strip() for b in args.ban.split(",") if b.strip()]
    if args.ban_file:
        ban_path = pathlib.Path(args.ban_file)
        if not ban_path.is_file():
            raise FileNotFoundError(f"废弃词表不存在或不可访问：{ban_path}")
        for line in ban_path.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                bans.append(line)
    return bans

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--ban"); ap.add_argument("--ban-file")
    args = ap.parse_args()
    if args.file:
        file_path = pathlib.Path(args.file)
        if not file_path.is_file():
            ap.error(f"稿件文件不存在或不可访问：{file_path}")
        text = file_path.read_text(encoding="utf-8-sig")
    else:
        text = sys.stdin.read()
    lines = text.splitlines()
    n_chars = len(re.sub(r"\s", "", text)) or 1
    out = []

    hits = []
    for i, ln in enumerate(lines, 1):
        for ph in AI_PHRASES:
            if ph in ln:
                hits.append((i, ph))
        if EMO_LABEL.search(ln):
            hits.append((i, "情绪贴标签：" + EMO_LABEL.search(ln).group(0)))
    out.append(f"## AI腔命中（共 {len(hits)} 处，千字 {len(hits)*1000/n_chars:.1f} 处）")
    out += [f"- 第{i}行：{p}" for i, p in hits[:40]] or ["- 无"]

    bans = load_bans(args)
    if bans:
        bh = [(i, b) for i, ln in enumerate(lines, 1) for b in bans if b in ln]
        out.append(f"\n## 废弃/禁用词命中（{len(bh)} 处）——必须清除")
        out += [f"- 第{i}行：{b}" for i, b in bh] or ["- 无"]

    sents = [s.strip() for s in SENT_SPLIT.split(text) if len(s.strip()) > 1]
    if len(sents) >= 8:
        lens = [len(s) for s in sents]
        sd = statistics.pstdev(lens)
        out.append(f"\n## 节奏：{len(sents)} 句，均长 {statistics.mean(lens):.1f}，标准差 {sd:.1f}")
        if sd < 6:
            out.append("- ⚠ 句长过于匀速，建议长短句交错")
        openers = {}
        for s in sents:
            openers[s[:2]] = openers.get(s[:2], 0) + 1
        top = max(openers.items(), key=lambda kv: kv[1])
        if top[1] / len(sents) > 0.25:
            out.append(f"- ⚠ 句首“{top[0]}”占比 {top[1]/len(sents):.0%}，句式单一")
        run = 1
        for a, b in zip(sents, sents[1:]):
            run = run + 1 if a[:2] == b[:2] else 1
            if run >= 3:
                out.append(f"- ⚠ 连续 3 句以“{a[:2]}”开头（疑似排比套路）：{a[:20]}…"); break
    print("\n".join(out))

if __name__ == "__main__":
    try:
        main()
    except (OSError, UnicodeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        sys.exit(2)
