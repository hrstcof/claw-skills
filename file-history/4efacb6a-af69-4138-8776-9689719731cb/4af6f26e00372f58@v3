#!/usr/bin/env python3
"""
WorkBuddy 产物 HTML 报告生成器
读取 scan_products.py 的 JSON 输出，生成带超链接的 HTML 报告
"""

import os
import sys
import json
import subprocess
import re
from datetime import datetime
from pathlib import Path
from collections import defaultdict

WORKBUDDY_ROOT = Path("C:/Users/hrstc/WorkBuddy")
SKILL_DIR = Path("C:/Users/hrstc/.workbuddy/skills/workbuddy-products/scripts")
REPORT_DIR = Path("C:/Users/hrstc/WorkBuddy/WorkBuddy产物总览")


def run_scan() -> list[dict]:
    """调用 scan_products.py 获取产物 JSON"""
    result = subprocess.run(
        [sys.executable, str(SKILL_DIR / "scan_products.py"), "--json"],
        capture_output=True, text=True,
        cwd=str(WORKBUDDY_ROOT)
    )
    if result.returncode != 0:
        print(f"[ERROR] 扫描失败: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    return json.loads(result.stdout)


def ext_icon(ext: str) -> str:
    """返回文件类型图标 emoji"""
    icons = {
        "md": "📝", "pdf": "📄", "docx": "📝", "doc": "📝",
        "pptx": "📊", "ppt": "📊", "xlsx": "📈", "xls": "📈",
        "html": "🌐", "htm": "🌐",
        "png": "🖼️", "jpg": "🖼️", "jpeg": "🖼️", "gif": "🖼️",
        "csv": "📋", "json": "📋",
    }
    return icons.get(ext.lower(), "📁")


def ext_color(ext: str) -> str:
    """返回文件类型对应颜色"""
    colors = {
        "md": "#4A90D9", "pdf": "#E74C3C", "docx": "#2980B9",
        "pptx": "#E67E22", "xlsx": "#27AE60", "html": "#9B59B6",
        "png": "#1ABC9C", "jpg": "#1ABC9C", "jpeg": "#1ABC9C",
        "csv": "#34495E", "json": "#34495E",
    }
    return colors.get(ext.lower(), "#7F8C8D")


def format_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    else:
        return f"{size / (1024 * 1024):.1f} MB"


def make_file_url(path: str) -> str:
    """将 Windows 路径转为 file:// URL"""
    return "file:///" + path.replace("\\", "/").replace(":", ":/")


def build_html(products: list[dict]) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    total = len(products)
    tasks = set(p["task_dir"] for p in products)

    # 统计
    ext_counter = defaultdict(int)
    for p in products:
        ext_counter[p["ext"]] += 1

    # 按任务分组
    by_task = defaultdict(list)
    for p in sorted(products, key=lambda x: x["mtime_iso"], reverse=True):
        by_task[p["task_dir"]].append(p)

    # 排序任务目录（最新的在前）
    sorted_tasks = sorted(by_task.keys(),
                          key=lambda t: max(p["mtime_iso"] for p in by_task[t]),
                          reverse=True)

    rows = []
    # 统计摘要卡片
    cards_html = ""
    for ext, count in sorted(ext_counter.items(), key=lambda x: -x[1]):
        cards_html += f"""
        <div class="stat-card">
            <span class="stat-icon">{ext_icon(ext)}</span>
            <span class="stat-count">{count}</span>
            <span class="stat-label">.{ext}</span>
        </div>"""

    # 产物列表
    list_html = ""
    for task in sorted_tasks:
        items = by_task[task]
        # 文件夹路径 = WORKBUDDY_ROOT / task
        folder_url = make_file_url(str(WORKBUDDY_ROOT / task))
        items_html = ""
        for p in items:
            url = make_file_url(p["path"])
            icon = ext_icon(p["ext"])
            color = ext_color(p["ext"])
            fname = os.path.basename(p["rel_path"])
            # 显示相对路径（去掉任务目录前缀），文件夹路径显示为 WORKBUDDY/tasks/...
            sub_path = os.path.join(*Path(p["rel_path"]).parts[1:]) if len(Path(p["rel_path"]).parts) > 1 else ""
            items_html += f"""
            <li class="file-item">
                <span class="file-icon" style="background:{color}20;color:{color}">{icon}</span>
                <div class="file-info">
                    <a href="{url}" class="file-name" target="_blank" title="{p['path']}">{fname}</a>
                    <span class="file-meta">{format_size(p['size'])} · {p['mtime']} · {sub_path}</span>
                </div>
                <a href="{url}" class="open-btn" target="_blank" title="在文件资源管理器中打开">🔗</a>
            </li>"""

        list_html += f"""
        <div class="task-group">
            <div class="task-header">
                <span class="task-icon">📁</span>
                <span class="task-name">{task}</span>
                <span class="task-count">{len(items)} 个文件</span>
                <a href="{folder_url}" class="folder-btn" target="_blank" title="在文件资源管理器中打开此文件夹">📂</a>
            </div>
            <ul class="file-list">{items_html}
            </ul>
        </div>"""

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>WorkBuddy 产物总览</title>
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:"Segoe UI","Microsoft YaHei",sans-serif; background:#F0F2F5;
        color:#1F2937; min-height:100vh; padding:2rem; }}
.container {{ max-width:960px; margin:0 auto; }}
.header {{ text-align:center; margin-bottom:2rem; }}
.header h1 {{ font-size:1.75rem; color:#111827; margin-bottom:.5rem; }}
.header .subtitle {{ color:#6B7280; font-size:.9rem; }}
.header .meta {{ margin-top:.5rem; font-size:.8rem; color:#9CA3AF; }}

.stats-bar {{ display:flex; gap:1rem; justify-content:center;
              margin-bottom:2rem; flex-wrap:wrap; }}
.stat-card {{ background:white; border-radius:12px; padding:1rem 1.5rem;
             display:flex; align-items:center; gap:.5rem;
             box-shadow:0 1px 3px rgba(0,0,0,.1); min-width:100px; }}
.stat-icon {{ font-size:1.5rem; }}
.stat-count {{ font-size:1.5rem; font-weight:700; color:#111827; }}
.stat-label {{ font-size:.8rem; color:#6B7280; }}

.legend {{ text-align:center; margin-bottom:1.5rem; }}
.legend span {{ display:inline-block; margin:0 .75rem; font-size:.8rem; color:#6B7280; }}

.task-group {{ background:white; border-radius:12px; margin-bottom:1rem;
               overflow:hidden; box-shadow:0 1px 3px rgba(0,0,0,.08); }}
.task-header {{ background:#F9FAFB; padding:.75rem 1.25rem;
                border-bottom:1px solid #E5E7EB; display:flex;
                align-items:center; gap:.5rem; }}
.task-icon {{ font-size:1rem; }}
.task-name {{ font-weight:600; color:#374151; font-size:.9rem; flex:1; }}
.task-count {{ background:#E5E7EB; color:#6B7280; border-radius:20px;
               font-size:.7rem; padding:.1rem .5rem; }}
.folder-btn {{ color:#6B7280; text-decoration:none; font-size:.9rem;
             margin-left:.5rem; border-radius:4px; padding:.1rem .3rem;
             transition:background .15s; }}
.folder-btn:hover {{ background:#D1D5DB; color:#374151; }}

.file-list {{ list-style:none; }}
.file-item {{ display:flex; align-items:center; padding:.65rem 1.25rem;
              border-bottom:1px solid #F3F4F6; gap:.75rem;
              transition:background .15s; }}
.file-item:last-child {{ border-bottom:none; }}
.file-item:hover {{ background:#F9FAFB; }}
.file-icon {{ width:2rem; height:2rem; border-radius:6px; display:flex;
              align-items:center; justify-content:center; font-size:1rem;
              flex-shrink:0; }}
.file-info {{ flex:1; min-width:0; }}
.file-name {{ display:block; font-weight:500; color:#111827; font-size:.875rem;
              text-decoration:none; white-space:nowrap; overflow:hidden;
              text-overflow:ellipsis; }}
.file-name:hover {{ color:#4A90D9; text-decoration:underline; }}
.file-meta {{ font-size:.75rem; color:#9CA3AF; margin-top:.1rem;
             white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:100%; }}
.open-btn {{ color:#9CA3AF; text-decoration:none; font-size:.85rem;
             padding:.2rem .4rem; border-radius:4px;
             transition:background .15s; flex-shrink:0; }}
.open-btn:hover {{ background:#E5E7EB; color:#374151; }}

.footer {{ text-align:center; margin-top:2rem; color:#9CA3AF; font-size:.75rem; }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <h1>📦 WorkBuddy 产物总览</h1>
    <p class="subtitle">所有保存在本地的交付物，点击文件名可直接打开</p>
    <p class="meta">扫描时间：{now_str} &nbsp;|&nbsp; 共 <strong>{total}</strong> 个产物，分布在 <strong>{len(tasks)}</strong> 个任务目录</p>
  </div>

  <div class="stats-bar">
    <div class="stat-card">
      <span class="stat-icon">📁</span>
      <span class="stat-count">{len(tasks)}</span>
      <span class="stat-label">任务</span>
    </div>
    <div class="stat-card">
      <span class="stat-icon">📄</span>
      <span class="stat-count">{total}</span>
      <span class="stat-label">产物</span>
    </div>
    {cards_html}
  </div>

  <div class="legend">
    <span>💡 点击文件名打开文件</span>
    <span>📂 点击文件夹图标跳转所在目录</span>
  </div>

  <div class="task-groups">
    {list_html}
  </div>

  <div class="footer">
    由 WorkBuddy · workbuddy-products skill 自动生成 &nbsp;|&nbsp;
    {WORKBUDDY_ROOT}
  </div>
</div>
</body>
</html>"""
    return html


def main():
    products = run_scan()

    # 确保报告目录存在
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    # 生成带时间戳的 HTML 报告
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = REPORT_DIR / f"WorkBuddy产物总览_{ts}.html"
    report_path.write_text(build_html(products), encoding="utf-8")
    print(f"[OK] HTML 报告已生成：{report_path}")

    # 同时生成一份不带时间戳的「最新」版本，方便直接查看
    latest_path = REPORT_DIR / "WorkBuddy产物总览_最新.html"
    latest_path.write_text(build_html(products), encoding="utf-8")
    print(f"[OK] 最新报告已同步：{latest_path}")


if __name__ == "__main__":
    main()
