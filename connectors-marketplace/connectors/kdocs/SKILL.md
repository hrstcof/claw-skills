---
name: kdocs
description: "金山文档（WPS 云文档）MCP Skill。当用户提及金山文档、Kdocs、云文档、在线文档、协作文档、智能文档、云表格、在线表格、智能表格、多维表格、在线 PDF、演示文稿、PPT、知识库等意图时使用。支持：新建多种文档（Word/Excel/PDF/PPT/智能表格/多维表格/智能文档）、读取与搜索文档内容、更新文档内容、分享文档、浏览目录与移动重命名归类整理、标签管理与收藏、最近访问与回收站还原、知识库空间与文档管理、接龙转表格、信息收集表单生成、网页剪藏、文档总结与内容生成、AI PPT 生成、PDF 拆分导出提取。"
---

# 金山文档 MCP Skill

金山文档 Skill 提供了一套完整的在线文档操作工具，通过 MCP 协议直接调用，支持创建、查询、读取、编辑、分享、移动多种类型的在线文档。

## 调用方式

所有工具通过 MCP function call 直接调用，无需额外 CLI 工具：

```json
{"name": "search_files", "arguments": {"keyword": "周报", "type": "all"}}
{"name": "read_file_content", "arguments": {"drive_id": "xxx", "file_id": "xxx", "format": "markdown"}}
{"name": "otl.insert_content", "arguments": {"file_id": "xxx", "content": "hello"}}
```

---

## 操作限制

### 高风险（不可逆操作）

| 工具 | 约束 |
|------|------|
| `otl.block_delete` | **用户确认**：删除不可逆，执行前必须确认删除范围；**前置检查**：先 `otl.block_query` 确认待删除块的内容 |
| `dbsheet.delete_sheet` | **前置检查**：`get_schema` 核对数据表名称；**用户确认**：不可恢复，必须确认 |
| `kwiki.close_knowledge_view` | **用户确认**：关闭知识库不可恢复；**前置检查**：`kwiki.get_knowledge_view` 确认目标 |
| `dbsheet.delete_view` | **前置检查**：`get_schema` 核对视图；**用户确认**：不可恢复 |
| `dbsheet.delete_fields` | **前置检查**：`get_schema` 核对字段；**用户确认**：字段数据永久丢失 |
| `cancel_share`（mode=delete） | **用户确认**：永久删除分享链接；建议优先 mode=pause |
| `kwiki.delete_item` | **前置检查**：`kwiki.list_items` 确认；**用户确认**：非空文件夹会连带删除 |
| `dbsheet.delete_records` | **前置检查**：`list_records` 核对记录；**用户确认**：批量删除不可恢复 |

### 中风险（影响较大操作）

| 工具 | 约束 |
|------|------|
| `create_file` | **前置检查**：`search_files` 查重避免同名；**后置验证**：`get_file_info` 确认已创建 |
| `otl.insert_content` | **前置检查**：先 `otl.block_query` 读取现有内容 |
| `upload_file` | **后置验证**：`read_file_content` 确认写入结果 |
| `move_file` | **用户确认**（批量）：确认文件列表和目标；**后置验证**：`get_file_info` 确认 |
| `share_file` | **禁止**：未经用户明确要求，禁止调用 |
| `dbsheet.create_records` | **后置验证**：`list_records` 确认记录已创建 |
| `dbsheet.update_records` | **前置检查**：`get_record` 确认目标存在；**后置验证**：`get_record` 确认更新 |

---

## 能力范围

### 支持的文档类型

| 类型 | 别名 | 文件后缀 | 说明 | 详细参考 |
|------|------|----------|------|----------|
| **智能文档** 首选 | ap | .otl | 排版美观，支持丰富组件 | `references/otl_references.md` |
| 表格 | et / Excel | .xlsx | 数据表格专用 | `references/sheet_references.md` |
| PDF文档 | pdf | .pdf | PDF 文档专用 | `references/pdf_references.md` |
| 文字文档 | wps / Word | .docx | 传统格式 | `references/wps_references.md` |
| 演示文稿 | wpp | .pptx | PPT 文档专用 | `references/pptx_references.md` |
| 智能表格 | as | .ksheet | 结构化表格，支持多视图、字段管理 | `references/sheet_references.md` |
| 多维表格 | db / dbsheet | .dbt | 多数据表、丰富字段类型与视图 | `references/dbsheet_reference.md` |

### 工具总览

| 类别 | 工具名 | 功能 |
|------|--------|------|
| **写文档** | `create_file` | 在云盘下新建文件或文件夹 |
| **写文档** | `scrape_url` | 网页剪藏，抓取网页内容并自动保存为智能文档 |
| **写文档** | `scrape_progress` | 查询网页剪藏任务进度 |
| **写文档** | `upload_file` | 全量上传写入文件（更新已有 docx/pdf 或新建并上传） |
| **写文档** | `upload_attachment` | 向已有文档上传附件，支持 URL 或 Base64 |
| **读文档** | `list_files` | 获取指定文件夹下的子文件列表 |
| **读文档** | `download_file` | 获取文件下载信息 |
| **用文档** | `read_file_content` | 文档内容抽取为 Markdown/纯文本 |
| **用文档** | `search_files` | 文件（夹）搜索 |
| **用文档** | `get_file_link` | 获取文件的云文档在线访问链接 |
| **管文档** | `move_file` | 批量移动文件(夹) |
| **管文档** | `rename_file` | 重命名文件（夹） |
| **管文档** | `share_file` | 开启文件分享 |
| **管文档** | `set_share_permission` | 修改分享链接属性 |
| **管文档** | `cancel_share` | 取消文件分享 |
| **管文档** | `get_share_info` | 获取分享链接信息 |
| **管文档** | `get_file_info` | 获取文件（夹）详细信息 |
| **管文档** | `list_labels` | 分页获取云盘自定义标签列表 |
| **管文档** | `create_label` | 创建自定义标签 |
| **管文档** | `get_label_meta` | 获取单个标签详情 |
| **管文档** | `get_label_objects` | 获取某标签下的对象列表 |
| **管文档** | `batch_add_label_objects` | 批量为文档添加标签 |
| **管文档** | `batch_remove_label_objects` | 批量取消标签 |
| **管文档** | `list_star_items` | 获取收藏列表 |
| **管文档** | `batch_create_star_items` | 批量添加收藏 |
| **管文档** | `batch_delete_star_items` | 批量移除收藏 |
| **管文档** | `list_latest_items` | 获取最近访问文档列表 |
| **管文档** | `copy_file` | 复制文件到指定目录 |
| **管文档** | `check_file_name` | 检查目录下文件名是否已存在 |
| **管文档** | `list_deleted_files` | 获取回收站文件列表 |
| **管文档** | `restore_deleted_file` | 回收站还原 |
| **表格类** | `sheet.*` | Excel (.xlsx) 与智能表格 (.ksheet) 操作 |
| **智能文档类** | `otl.*` | 智能文档块级操作 |
| **多维表格类** | `dbsheet.*` | 多维表格操作 |
| **演示文稿类** | `wpp.*` | PPT 操作 |
| **AI PPT 类** | `aippt.*` | AI PPT 问卷、研究、大纲与生成 |
| **文字文档类** | `wps.*` | 在线文字文档操作 |
| **PDF 类** | `pdf.*` | PDF 页数查询与页面提取 |
| **知识库类** | `kwiki.*` | 个人知识库空间与资料管理 |

### 不支持的操作

- 无批量删除文件工具（仅支持移动）
- 无文件权限精细管控（仅支持分享链接级别）
- 无文件版本回滚
- 无实时协同编辑控制
- CSV 文件不支持在线读取

完整参数、示例与返回值见 `references/api_references.md`。

---

## 操作指南

### 获取文件标识指南

大多数工具需要 `file_id` 和 `drive_id` 参数。按用户提供的信息选择定位方式：

| 用户提供 | 定位方式 |
|---------|---------|
| 文件名/关键词 | `search_files` → 返回结果中包含 `file_id` 和 `drive_id` |
| 文档链接 | 从 URL 提取 `link_id` → `get_share_info(link_id)` → 取 `file_id` 和 `drive_id` |
| 已知 `file_id` | `get_file_info(file_id)` → 补充获取 `drive_id` |
| 创建文件（指定目录） | `search_files` 搜索目标目录 → 取 `drive_id` 和 `file_id`（作为 `parent_id`） |
| 创建文件（未指定目录） | `list_files(parent_id="0", page_size=1)` → 取 `drive_id`，`parent_id="0"` |

> 根目录的 `parent_id` 固定为 `"0"`。

#### 文档链接解析

当链接域名为 `365.kdocs.cn` 或 `www.kdocs.cn` 时，按路径格式提取末尾的 `link_id`：

| 路径格式 | 提取规则 |
|---------|---------|
| `/l/<link_id>` | 文件分享链接 |
| `/folder/<link_id>` | 文件夹分享链接 |
| `/view/l/<link_id>` | 文件预览链接 |

提取后调用 `get_share_info(link_id)` 获取 `file_id` 和 `drive_id`。

> **AIPPT 快捷方式**：用户提供金山文档链接要求生成 PPT 时，`link_id` 可直接以 `type: "v7_file_id"` 传入 `aippt.doc_outline_options`，无需先调用 `get_share_info`。

### 文件读取指南

不同文件类型使用不同的读取工具：

**智能文档**（.otl）— 优先用 `otl.block_query`：
- `otl.block_query`（`blockIds: ["doc"]`）完整获取文档块结构与内容
- `read_file_content` 对 otl 存在内容遗漏风险，仅在需要导出 Markdown 时使用

**文字文档 / PDF**（.docx / .pdf）— 用 `read_file_content`：
- 返回 Markdown，可直接用于 AI 分析

**表格类**（.xlsx / .ksheet）— **勿用 `read_file_content`**：
1. `sheet.get_sheets_info` 获取工作表列表
2. `sheet.get_range_data` 按范围读取数据

**多维表格**（.dbt）— **勿用 `read_file_content`**：
1. `dbsheet.get_schema` 获取结构
2. `dbsheet.list_records` / `dbsheet.get_record` 读取记录

**CSV**（.csv）— **不支持在线读取**，建议转为 .xlsx

### 文件创建与写入指南

#### 类型选择决策树

```
用户需要创建文档
├── 需要丰富排版/图文混排？ → otl（智能文档）首选
├── 需要表格/数据处理？
│   ├── 简单表格数据 → xlsx
│   ├── 需要多视图/字段管理 → ksheet（智能表格）
│   └── 需要多数据表、关联、丰富字段 → dbt（多维表格）
├── 需要生成 PDF？ → pdf
├── 需要兼容 Word？ → docx
├── 需要生成 PPT？ → pptx
└── 不确定 → otl（智能文档）默认推荐
```

#### 写入流程

**智能文档**（.otl）— **勿用 `upload_file`**：
- 新建：`create_file` → `otl.insert_content`
- 更新：`otl.insert_content`（`pos=begin` 或 `pos=end`）

**文字文档**（.docx）：
- 新建：`create_file` → `upload_file(file_id, content_base64, content_format="markdown")`
- 更新：`upload_file(file_id, content_base64)` 全量覆盖

**PDF**（.pdf）— 新建无需 `create_file`：
- `upload_file(drive_id, parent_id, name="xxx.pdf", content_base64=...)`

**表格**（.xlsx / .ksheet）：
- 新建：`create_file` → `sheet.update_range_data`
- 更新：`sheet.update_range_data`

**多维表格**（.dbt）：
- 新建：`create_file` → `dbsheet.create_sheet` → `dbsheet.create_fields` → `dbsheet.create_records`
- 更新：`dbsheet.update_records` / `dbsheet.create_records`

**演示文稿**（.pptx）：
- AI 主题生成：见 `references/workflows/topic-ppt.md`
- AI 文档生成：见 `references/workflows/doc-ppt.md`

---

## 核心工作流

### 创建并写入文档

```
步骤1 — 获取 drive_id 和 parent_id：
┌─ 用户指定了目录名   → search_files(keyword="目录名", file_type="folder") → 取 drive_id + file_id 作为 parent_id
├─ 用户给了文档链接   → get_share_info(link_id) → 取 drive_id
├─ 上下文已有 drive_id → 直接复用
└─ 用户未指定位置     → list_files(parent_id="0", page_size=1) → 取 drive_id，parent_id="0"

步骤2 — 创建文档：
create_file(drive_id=..., parent_id=..., name="文件名.后缀", file_type="file") → file_id

步骤3 — 写入内容：
├─ .docx / .pdf  → upload_file(file_id=..., content_base64=..., content_format="markdown")
└─ .otl 智能文档  → otl.insert_content(file_id=..., content="Markdown文本", pos="begin")
```

### 网页剪藏

> 当用户要求保存网页/URL 到金山文档时，直接调用 `scrape_url`。

```
步骤 1: scrape_url(url="https://example.com") → job_id
步骤 2: scrape_progress(job_id=xxx) → 轮询（每 2-5 秒）
         status: 1=完成, -1=失败, 其他=进行中
步骤 3: get_file_link(file_id=scrape_file_id) → 文档链接
```

### 搜索-读取-汇报撰写

`search_files` → `read_file_content`（多次）→ AI 分析 → `create_file` → `upload_file` → `get_file_link`

### 智能分类整理

```
步骤 1: 定位目录（search_files 或 list_files）
步骤 2: list_files 收集所有文件（翻页）
步骤 3: read_file_content 批量读取
步骤 4: AI 分类 → 向用户确认方案
步骤 5: create_file(folder) + move_file
```

### 标签管理

`list_labels` → `create_label`（如需）→ `batch_add_label_objects`
按标签检索：`get_label_objects(label_id, object_type="file")`

### 更多工作流

| 流程 | 说明 | 详细参考 |
|------|------|---------|
| AI 主题生成 PPT | 问卷→研究→大纲→生成上传 | `references/workflows/topic-ppt.md` |
| AI 文档生成 PPT | 会话→解析→大纲→美化→生成 | `references/workflows/doc-ppt.md` |
| 接龙转表格 | 识别接龙文本→提取→转在线表格 | `references/workflows/jielong-to-table.md` |
| 信息收集表单 | 需求→设计表头→创建表格 | `references/workflows/form-generator.md` |
| 知识智能整理 | 零散内容结构化重组 | `references/workflows/knowledge-format.md` |
| 知识一键存入 | 网页/文件/文本保存到知识库 | `references/workflows/knowledge-save.md` |
| 表格美化 | 读取→格式美化→数据规范化 | `references/workflows/table-beautify.md` |

---

## 操作守护规则

> **原则：不信任操作返回的 `code: 0`。用独立的读取请求验证实际结果。**

> **交付展示**：凡涉及创建新文档的操作，验证通过后必须调用 `get_file_link` 获取链接展示给用户。

### 错误速查表

| 错误特征 | 原因 | 处理方式 |
|----------|------|----------|
| `400006` / 鉴权失败 | Token 过期或未配置 | 检查 MCP 服务配置中的 Authorization header |
| 搜索无结果 | 关键词过精确 / 索引延迟 | 缩短关键词 / 等待 3-5 秒重试 |
| 读取内容为空 | 文件无内容或格式不支持 | 确认文件非空且后缀正确 |
| `read_file_content` 对 .csv 长时间 running | CSV 不支持 | 建议转 .xlsx 后用 `sheet.*` |
| 创建文件失败 | 文件名后缀不正确 | 检查后缀 |
| 移动文件失败 | 目标文件夹不存在 | 先搜索确认或创建文件夹 |
| HTTP 5xx / 超时 | 服务端故障 | 等 3 秒重试 1 次 |
| 验证不通过 | 写入未生效或延迟 | 等 2 秒重新验证 |

### 幂等性与重试

| 操作 | 幂等 | 重试策略 |
|------|------|----------|
| 所有读取操作 | ✅ | 可安全重试 |
| `create_file` | ❌ | 重试前 `search_files` 检查是否已创建 |
| `scrape_url` | ❌ | 重试前查 `scrape_progress` 确认状态 |
| `upload_file` | ✅ | 可重试，以最后一次为准 |
| `move_file` | ✅ | 可重试 |
| `share_file` | ✅ | 可重试 |
| `cancel_share`（delete） | ❌ | 禁止重试 |

---

## 工具组合速查

| 用户需求 | 推荐工具组合 |
|----------|-------------|
| 找文档 | `search_files` |
| 找 + 读 | `search_files` → `read_file_content` |
| 找 + 读 + 写新 | `search_files` → `read_file_content` → `create_file` → `upload_file` |
| 找 + 读 + 更新 | `search_files` → `read_file_content` → `upload_file`（传 file_id） |
| 浏览目录 | `list_files` |
| 整理归类 | `list_files` → `read_file_content` → `create_file(folder)` → `move_file` |
| 网页保存 | `scrape_url` → `scrape_progress` → `get_file_link` |
| 分享文档 | `share_file` → `set_share_permission` |
| 获取链接 | `get_file_link` |
| 新建标签并打标 | `create_label` → `batch_add_label_objects` |
| 回收站恢复 | `list_deleted_files` → `restore_deleted_file` |
| 知识库存入 | `kwiki.get_knowledge_view` → `scrape_url` / `upload_file` → `kwiki.import_cloud_doc` |
| 多维表格查询 | `dbsheet.get_schema` → `dbsheet.list_records` |
| 表格数据写入 | `create_file(.ksheet)` → `sheet.update_range_data` |

---

## 安全约束

- 凭据由 MCP 运行时管理，Skill 自身不存储、不记录
- 无状态代理，不缓存任何文档内容或业务数据
- 仅在用户主动发起操作时调用对应工具
- 大体积 Base64 禁止在对话中逐 token 生成，应编写脚本完成文件读取和编码
