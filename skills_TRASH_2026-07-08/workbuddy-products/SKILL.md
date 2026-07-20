---
name: workbuddy-products
description: "扫描并管理 WorkBuddy 所有本地产物（交付物）。当用户说「查看产物」「管理输出文件」「看看我有哪些报告」「列出所有 PDF」「产物在哪里」等意图时触发。支持按类型、日期、任务筛选，生成结构化报告。"
agent_created: true
---

# WorkBuddy 产物管理器

## 功能概述

扫描 `C:\Users\hrstc\WorkBuddy\` 下所有任务目录，精准识别并列出用户交付物，过滤内部系统文件。

## 产物定义（纳入范围）

以下文件视为「产物」：
- `*.pdf` — 研究报告、导出的 PDF
- `*.docx` — Word 文档
- `*.pptx` — 演示文稿
- `*.xlsx` — Excel 表格
- `*.html` — 生成的 HTML 页面
- `*.md` — 研究报告/文档（排除 `.workbuddy/` 内部的 memory 文件）
- `*.png` / `*.jpg` / `*.jpeg` — 生成的图片/图表（排除 `node_modules/` 和临时目录）
- `*.csv` — 数据导出

## 过滤规则（必须排除）

以下路径/文件 **不视为产物**，扫描时必须排除：
- `.workbuddy/` 目录下的所有文件（memory 等内部文件）
- `node_modules/` 目录
- `.git/` 目录
- `__pycache__/` 目录
- `tmp/` 目录
- `automation-*` 目录（自动化运行时临时目录）
- `scripts/` 目录（skill 自身的脚本）

## 使用方式

### 1. 全盘扫描（默认）

直接运行脚本，扫描所有产物并生成报告：

```bash
python "C:/Users/hrstc/.workbuddy/skills/workbuddy-products/scripts/scan_products.py"
```

输出：按任务目录分组的产物清单，含文件名、大小、修改时间。

### 2. 按文件类型筛选

```bash
python "C:/Users/hrstc/.workbuddy/skills/workbuddy-products/scripts/scan_products.py" --type pdf,docx
```

### 3. 按日期筛选

```bash
python "C:/Users/hrstc/.workbuddy/skills/workbuddy-products/scripts/scan_products.py" --after 2026-05-01
```

### 4. 导出 JSON（供后续处理）

```bash
python "C:/Users/hrstc/.workbuddy/skills/workbuddy-products/scripts/scan_products.py" --json
```

## 执行流程

1. 运行 `scan_products.py`，传入用户指定的筛选参数
2. 脚本输出 Markdown 格式报告（含统计摘要）
3. 将报告写入 workspace 根目录 `产物清单_YYYYMMDD.md`
4. 用 `open_result_view` 展示报告给用户
5. 若用户要求「打开某个文件」，使用对应工具打开该文件路径

## 报告格式

```markdown
# WorkBuddy 产物清单
> 扫描时间：YYYY-MM-DD HH:MM | 共 N 个产物，分布在 M 个任务中

## 统计摘要
| 类型 | 数量 |
|------|------|
| PDF  |  X   |
| MD   |  X   |

## 按任务分组

### 2026-05-09-task-17
- `报告.pdf` (1.2 MB, 2026-05-09 14:30)

### 2026-05-07-task-6
- `AI人工智能发展历程.pptx` (3.4 MB, 2026-05-07 10:15)
```

## 参数说明

| 参数 | 说明 | 示例 |
|------|------|------|
| `--type` | 文件扩展名筛选（逗号分隔，不含点） | `--type pdf,docx,pptx` |
| `--after` | 只显示指定日期之后的文件 | `--after 2026-05-01` |
| `--before` | 只显示指定日期之前的文件 | `--before 2026-05-10` |
| `--json` | 输出 JSON 格式（不打印 Markdown） | `--json` |
| `--dir` | 指定扫描根目录（默认 WorkBuddy 目录） | `--dir C:/path` |

## 注意事项

- 路径中的反斜杠需转义为 `\\` 或改用正斜杠 `/`
- 报告文件保存在**当前 workspace 根目录**，文件名含日期戳，不覆盖历史报告
- 若产物数量为 0，说明过滤条件过严或路径有误，需提示用户检查
