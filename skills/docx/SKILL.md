---
name: docx
description: "Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files). Triggers include: any mention of 'Word doc', 'word document', '.docx', or requests to produce professional documents with formatting like tables of contents, headings, page numbers, or letterheads. Also use when extracting or reorganizing content from .docx files, inserting or replacing images in documents, performing find-and-replace in Word files, working with tracked changes or comments, or converting content into a polished Word document. If the user asks for a 'report', 'memo', 'letter', 'template', or similar deliverable as a Word or .docx file, use this skill. Do NOT use for PDFs, spreadsheets, Google Docs, or general coding tasks unrelated to document generation."
metadata:
  {
    "openclaw":
      {
        "emoji": "📝",
        "requires": { "anyBins": ["python-docx"] },
        "install":
          [
            {
              "id": "pip",
              "kind": "pip",
              "package": "python-docx",
              "bins": [],
              "label": "Install python-docx",
            },
          ],
      },
  }
---

# Word Document (docx) Skill

Create, read, edit, and format Word documents with professional formatting.

## 何时使用

- 用户请求创建、编辑或读取 `.docx` 文件
- 需要生成报告、备忘录、信函、模板等 Word 文档
- 需要添加目录、页眉页脚、页码等格式元素
- 需要在文档中插入图片、表格或处理图文混排
- 需要查找替换、批注、修订等文档操作
- 需要将内容转换为格式化的 Word 文档

## 不适用场景

- PDF 操作（使用 pdf 技能）
- 电子表格处理（使用 xlsx 技能）
- 演示文稿制作（使用 pptx 技能）
- 纯代码开发任务

## 默认工作流

1. **确认需求**：文档类型、内容结构、格式要求、输出格式
2. **收集素材**：原始文件、模板、图片、数据等
3. **实施操作**：创建或编辑文档，添加格式
4. **质量检查**：验证内容完整性、格式正确性
5. **交付文件**：提供可下载的 .docx 文件

## 高频任务模板

### 1) 创建新文档

```
- 确定文档结构（标题层级、章节划分）
- 创建 Document 对象
- 添加标题（Heading 1/2/3）
- 添加正文段落
- 添加目录（如需要）
- 应用样式和格式
- 保存为 .docx 文件
```

### 2) 读取现有文档

```
- 打开 .docx 文件
- 提取段落、表格、图片
- 保留基本格式信息
- 输出结构化内容
```

### 3) 编辑文档

```
- 定位目标位置（段落、表格）
- 执行插入/删除/替换操作
- 更新目录（如有）
- 保存更改
```

### 4) 格式设置

- **标题样式**：Heading 1/2/3 对应文档层级
- **段落格式**：对齐、行距、缩进、段前段后
- **字体设置**：字体名称、大小、粗细、颜色
- **页面设置**：页边距、纸张大小、方向
- **目录**：自动生成或手动创建

## 常用工具

- `python-docx`：Python 库，用于程序化操作 Word 文档
- 文档结构操作：段落、表格、图片、样式
- 格式控制：字体、段落、页面布局

## 安全边界

- 未经用户同意，不覆盖原文件；默认另存为新版本
- 不处理包含敏感信息的文档（如需处理请确认授权）
- 文件路径使用通用占位符，不暴露个人路径

## 示例触发词

- "创建 Word 文档"
- "生成 .docx 文件"
- "编辑文档"
- "添加目录"
- "插入页码"
- "设置标题样式"
- "报告/备忘录/信函"
