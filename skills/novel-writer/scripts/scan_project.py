#!/usr/bin/env python3
"""Scan novel-project text files by content anchors; templates/examples are excluded from project counts."""
import argparse
import pathlib
import re
import sys

ANCHOR = re.compile(r"【锚点[｜|]([^｜|】]+)[｜|]([^】]+)】")
TEXT_EXT = {".md", ".txt", ".markdown"}
EXCLUDED_DIRS = {"assets", "examples", "references", "scripts", ".git", "__pycache__"}
PLACEHOLDERS = {"", "项目名", "项目名称", "填写项目名", "填写项目名称", "作品名", "填写作品名", "your-project", "project-name"}

ROLE_HINTS = [
    ("项目身份卡", ("项目身份卡",)),
    ("当前剧情状态卡", ("当前剧情状态卡",)),
    ("人物档案", ("人物档案",)),
    ("时间线账本", ("时间线账本",)),
    ("伏笔账本", ("伏笔账本",)),
    ("关键事件依据卡", ("关键事件依据卡",)),
    ("正史设定", ("正史设定", "世界观", "力量体系", "境界", "职级", "官制")),
    ("工作规划", ("细纲", "大纲", "章节计划")),
    ("参考素材", ("素材", "宝库", "参考资料")),
]

def is_placeholder(name):
    value = re.sub(r"[\s【】<>《》]", "", name).lower()
    return value in {re.sub(r"[\s【】<>《》]", "", x).lower() for x in PLACEHOLDERS} or value.startswith("填写")

def is_excluded(path):
    return any(part.lower() in EXCLUDED_DIRS for part in path.parts)

def classify(text, anchors):
    kinds = [kind.strip() for _, kind in anchors]
    if kinds:
        return "、".join(dict.fromkeys(kinds))
    title = next((line.strip("# 	") for line in text.splitlines() if line.strip()), "")
    if "协议" in title or "WSIP" in title:
        return "系统协议/参考规则"
    if "作家助手" in title:
        return "助手说明/参考规则"
    for role, keys in ROLE_HINTS:
        if any(key in text or key in title for key in keys):
            return role
    if re.search(r"第[一二三四五六七八九十百千0-9]+章", text):
        return "章节正文"
    return "未知"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", nargs="?", default="/mnt/user-data/uploads")
    args = ap.parse_args()
    root = pathlib.Path(args.directory)
    if not root.exists() or not root.is_dir():
        ap.error(f"目录不存在或不可访问：{root}")
    files = sorted(p for p in root.rglob("*") if p.is_file() and not is_excluded(p.relative_to(root)) and p.name.lower() != "skill.md" and not p.name.upper().startswith("CHANGELOG"))
    if not files:
        print("目录为空（排除技能模板、示例、参考资料和脚本目录后无文件）")
        return
    projects = {}
    for path in files:
        size = path.stat().st_size
        if path.suffix.lower() not in TEXT_EXT:
            print(f"[未解析] {path.name} ({size}B) 当前脚本不解析此格式；请使用环境支持的文件读取能力另行检查")
            continue
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            print(f"[读取失败] {path.name} ({size}B)：{exc}")
            continue
        anchors = ANCHOR.findall(text)
        real_anchors = [(name.strip(), kind.strip()) for name, kind in anchors if not is_placeholder(name.strip())]
        for project, kind in real_anchors:
            projects.setdefault(project, set()).add(kind)
        roles = classify(text, anchors)
        print(f"[脚本已解析] {path.name} ({size}B) 类型≈{roles} 锚点数={len(anchors)}")
        for name, kind in anchors[:8]:
            status = "（模板占位符，不计入项目）" if is_placeholder(name.strip()) else ""
            print(f"    · {name.strip()}｜{kind.strip()}{status}")
    print("\n真实项目归属（仅统计锚点中的非占位项目名）：")
    for project, kinds in projects.items():
        print(f"  - {project}: {', '.join(sorted(kinds))}")
    if len(projects) > 1:
        print("\n⚠ 检测到多个真实项目；请结合作者本轮任务确认当前项目。")
    elif not projects:
        print("\n未发现真实项目锚点；可根据实际读取内容草拟新项目档案。")
    else:
        print("\n检测到一个真实项目锚点；仍须由助手结合文件内容和当前任务确认归属。")
    print("\n注意：脚本解析成功不等于模型已完整阅读；请由助手实际读取后再标记 [已读取]。")

if __name__ == "__main__":
    main()
