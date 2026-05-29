#!/usr/bin/env python3
"""
WorkBuddy 产物扫描器
扫描 C:/Users/hrstc/WorkBuddy/ 下所有用户交付物，排除内部文件
"""

import os
import sys
import json
import argparse
from datetime import datetime, date
from pathlib import Path
from collections import defaultdict

# ── 配置 ────────────────────────────────────────────────────────────────────

WORKBUDDY_ROOT = Path("C:/Users/hrstc/WorkBuddy")

# 纳入的产物的扩展名（json 默认排除，需要时用 --type json 指定）
PRODUCT_EXTENSIONS = {
    ".pdf", ".docx", ".pptx", ".xlsx",
    ".html", ".htm",
    ".md",
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp",
    ".csv",
}

# 必须排除的目录名（精确匹配目录名，或路径包含这些片段）
EXCLUDE_DIR_PATTERNS = {
    ".workbuddy",
    ".codebuddy",
    "node_modules",
    ".git",
    "__pycache__",
    "tmp",
    "temp",
    "scripts",   # skill 自身的 scripts 目录
}

# 必须排除的路径片段（子字符串匹配）
EXCLUDE_PATH_CONTAINS = [
    "/.workbuddy/",
    "\\.workbuddy\\",
    "/node_modules/",
    "\\node_modules\\",
    "/.git/",
    "\\.git\\",
    "/__pycache__/",
    "\\__pycache__\\",
    "/automation-",
    "\\automation-",
    "/tmp/",
    "\\tmp\\",
    "/temp/",
    "\\temp\\",
]


# ── 工具函数 ────────────────────────────────────────────────────────────────

def should_exclude(path: Path) -> bool:
    """判断是否应排除该路径"""
    path_str = str(path.as_posix())
    # 路径片段排除
    for fragment in EXCLUDE_PATH_CONTAINS:
        if fragment in path_str:
            return True
    # 目录名精确排除（针对直接子目录）
    for part in path.parts:
        if part in EXCLUDE_DIR_PATTERNS:
            return True
    return False


def is_product_file(path: Path) -> bool:
    """判断文件是否属于「产物」"""
    if path.suffix.lower() not in PRODUCT_EXTENSIONS:
        return False
    if should_exclude(path):
        return False
    return True


def format_size(size_bytes: int) -> str:
    """格式化文件大小"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def scan_products(root: Path, after: str | None = None, before: str | None = None,
                  ext_filter: set[str] | None = None) -> list[dict]:
    """
    扫描产物文件，返回文件信息列表
    每个 dict: {path, rel_path, size, mtime, ext, task_dir}
    """
    results = []
    after_dt = datetime.strptime(after, "%Y-%m-%d").date() if after else None
    before_dt = datetime.strptime(before, "%Y-%m-%d").date() if before else None

    if not root.exists():
        print(f"[ERROR] 根目录不存在: {root}", file=sys.stderr)
        return results

    for dirpath, dirnames, filenames in os.walk(root):
        # 动态排除目录（避免进入 node_modules 等）
        dirnames[:] = [
            d for d in dirnames
            if d not in EXCLUDE_DIR_PATTERNS
            and "automation-" not in d
            and ".workbuddy" not in d
        ]

        for fname in filenames:
            fpath = Path(dirpath) / fname
            if not is_product_file(fpath):
                continue

            # 扩展名过滤
            if ext_filter and fpath.suffix.lower().lstrip(".") not in ext_filter:
                continue

            stat = fpath.stat()
            mtime = datetime.fromtimestamp(stat.st_mtime)
            mdate = mtime.date()

            # 日期过滤
            if after_dt and mdate < after_dt:
                continue
            if before_dt and mdate > before_dt:
                continue

            # 提取任务目录名
            rel = fpath.relative_to(root)
            task_dir = rel.parts[0] if len(rel.parts) > 0 else "(root)"

            results.append({
                "path": str(fpath),
                "rel_path": str(rel),
                "size": stat.st_size,
                "mtime": mtime.strftime("%Y-%m-%d %H:%M"),
                "mtime_iso": mtime.isoformat(),
                "ext": fpath.suffix.lower().lstrip("."),
                "task_dir": task_dir,
            })

    return results


def build_markdown(products: list[dict], root: Path) -> str:
    """生成 Markdown 格式报告"""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    total = len(products)
    tasks = set(p["task_dir"] for p in products)

    # 统计各类型数量
    ext_counter: dict[str, int] = defaultdict(int)
    for p in products:
        ext_counter[p["ext"]] += 1

    lines = []
    lines.append(f"# WorkBuddy 产物清单")
    lines.append(f"> 扫描时间：{now_str} | 共 **{total}** 个产物，分布在 **{len(tasks)}** 个任务中")
    lines.append(f"> 扫描范围：`{root}`")
    lines.append("")
    lines.append("## 统计摘要")
    lines.append("| 类型 | 数量 |")
    lines.append("|------|------|")
    for ext in sorted(ext_counter, key=ext_counter.get, reverse=True):
        lines.append(f"| .{ext} | {ext_counter[ext]} |")
    lines.append("")

    # 按任务分组
    lines.append("## 按任务分组")
    lines.append("")

    by_task: dict[str, list[dict]] = defaultdict(list)
    for p in products:
        by_task[p["task_dir"]].append(p)

    # 按任务目录名排序
    for task in sorted(by_task):
        items = by_task[task]
        lines.append(f"### {task} （{len(items)} 个文件）")
        lines.append("")
        for p in sorted(items, key=lambda x: x["mtime_iso"], reverse=True):
            size_str = format_size(p["size"])
            lines.append(f"- `{p['rel_path']}` — {size_str}，修改于 {p['mtime']}")
        lines.append("")

    if total == 0:
        lines.append("> ⚠️ 未找到任何产物，请检查过滤条件或扫描路径。")

    return "\n".join(lines)


def build_json(products: list[dict]) -> str:
    """生成 JSON 格式输出"""
    return json.dumps(products, ensure_ascii=False, indent=2)


# ── 主程序 ──────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="WorkBuddy 产物扫描器")
    parser.add_argument("--dir", default=str(WORKBUDDY_ROOT),
                        help="扫描根目录（默认 C:/Users/hrstc/WorkBuddy）")
    parser.add_argument("--type", default=None,
                        help="文件类型筛选，逗号分隔，不含点（如 pdf,docx,pptx）")
    parser.add_argument("--after", default=None,
                        help="仅包含该日期之后的文件（格式 YYYY-MM-DD）")
    parser.add_argument("--before", default=None,
                        help="仅包含该日期之前之前的文件（格式 YYYY-MM-DD）")
    parser.add_argument("--json", action="store_true",
                        help="输出 JSON 格式（不输出 Markdown）")
    parser.add_argument("--output", default=None,
                        help="将报告写入指定文件（Markdown 或 JSON）")
    args = parser.parse_args()

    root = Path(args.dir)
    ext_filter = None
    if args.type:
        ext_filter = set(t.strip().lower().lstrip(".") for t in args.type.split(",") if t.strip())

    print(f"[INFO] 扫描根目录：{root}", file=sys.stderr)
    if ext_filter:
        print(f"[INFO] 类型过滤：{ext_filter}", file=sys.stderr)

    products = scan_products(root, after=args.after, before=args.before, ext_filter=ext_filter)
    products.sort(key=lambda x: x["mtime_iso"], reverse=True)

    print(f"[INFO] 找到 {len(products)} 个产物", file=sys.stderr)

    if args.json:
        output = build_json(products)
    else:
        output = build_markdown(products, root)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"[INFO] 报告已写入：{args.output}", file=sys.stderr)
    else:
        # 默认写入 workspace 根目录
        ws = os.environ.get("WORKBUDDY_WORKSPACE", "")
        if ws:
            out_path = Path(ws) / f"产物清单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            out_path.write_text(output, encoding="utf-8")
            print(f"[INFO] 报告已写入：{out_path}", file=sys.stderr)

    # 输出结果（stdout 给调用者）
    print(output)


if __name__ == "__main__":
    main()
