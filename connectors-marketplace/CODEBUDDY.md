# ConnectorsConfig 连接器添加与更新规范

## 仓库结构

```text
ConnectorsConfig/
├── .cnb.yml                          # CI 配置（main push 后打包上传 COS）
├── README.md                         # 仓库说明
├── CODEBUDDY.md                      # 本规范文件
├── .codebuddy-connector/
│   └── connectors.json               # 连接器总索引（必须同步维护）
├── connectors/
│   └── <connector-name>/             # 每个连接器一个目录（kebab-case）
│       ├── connector-meta.json       # 连接器元信息
│       ├── mcp.json                  # MCP Server 连接配置
│       ├── icon.png                  # 连接器图标
│       └── skills/
│           └── SKILL.md              # Skill 描述文件（文件名固定）
└── icons/                            # 公共图标资源（可选）
```

---

## 一、新增连接器

### 步骤 1：创建目录

```bash
mkdir -p connectors/<connector-name>/skills
```

命名规则：小写英文 + 连字符（kebab-case），如 `fbs-connector`、`qq-mail`。

### 步骤 2：创建 `connector-meta.json`

连接器元信息文件，字段规范：

```json
{
  "name": "显示名称（中文）",
  "name_en": "English Display Name",
  "description": "英文描述（主描述）",
  "description_zh": "中文描述",
  "description_en": "英文描述",
  "source": "<connector-name>",
  "icon": "icon.png",
  "examples_zh": [
    "中文使用示例1",
    "中文使用示例2"
  ],
  "examples_en": [
    "English example 1",
    "English example 2"
  ],
  "version": "1.0.0"
}
```

**字段说明：**

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | ✅ | 连接器显示名称（中文） |
| `name_en` | ✅ | 连接器显示名称（英文） |
| `description` | ✅ | 主描述（英文） |
| `description_zh` | ✅ | 中文描述 |
| `description_en` | ✅ | 英文描述 |
| `source` | ✅ | 连接器标识，与目录名一致 |
| `icon` | ✅ | 图标文件名（放在同级目录） |
| `examples_zh` | ✅ | 中文使用示例（3-5 条） |
| `examples_en` | ✅ | 英文使用示例（3-5 条） |
| `version` | ✅ | 语义化版本号 |

### 步骤 3：创建 `mcp.json`

MCP Server 连接配置：

```json
{
  "mcpServers": {
    "<server-key>": {
      "type": "streamableHttp",
      "url": "https://example.com/mcp",
      "timeout": 30000
    }
  }
}
```

**字段说明：**

| 字段 | 说明 |
|------|------|
| `type` | 连接类型（`streamableHttp` / `sse`） |
| `url` | MCP 服务地址 |
| `timeout` | 超时时间（毫秒） |

### 步骤 4：创建 Skill 文件

在 `skills/` 目录下创建 `SKILL.md`（文件名必须是 `SKILL.md`）：

```markdown
---
name: <connector-name>
description: "英文描述"
description_zh: "中文描述"
description_en: "英文描述"
version: "1.0.0"
author: "作者/组织名"
---

# 连接器名称 Skill

正文内容：调用原则、工具说明、典型流程、错误处理等。
```

**Frontmatter 必填字段：** `name`、`description`、`description_zh`、`description_en`、`version`

### 步骤 5：添加图标

将 `icon.png` 放入连接器目录，建议尺寸 128x128 或 256x256，PNG 格式。

### 步骤 6：更新总索引 `.codebuddy-connector/connectors.json`

在 `connectors` 数组中追加条目：

```json
{
  "id": "<connector-name>",
  "name": "显示名称",
  "name_en": "English Display Name",
  "description": "英文描述",
  "description_zh": "中文描述",
  "description_en": "英文描述",
  "source": "<connector-name>",
  "examples_zh": ["..."],
  "examples_en": ["..."]
}
```

> ⚠️ `connectors.json` 中的描述和示例必须与 `connector-meta.json` 保持一致。

---

## 二、更新连接器

### 更新原则

1. **一致性**：`connector-meta.json`、`skills/*.md`、`.codebuddy-connector/connectors.json` 三处信息必须同步更新。
2. **版本递增**：每次更新 `connector-meta.json` 中的 `version` 字段须递增（遵循语义化版本）。
3. **增量变更**：优先增量修改，便于审阅与回滚。
4. **分支隔离**：基于 main 创建独立分支进行修改，分支命名建议 `update/<connector-name>`。

### 常见更新场景

| 场景 | 需更新的文件 |
|------|-------------|
| 新增/移除 MCP 工具 | `skills/SKILL.md`（工具说明表）、`connector-meta.json`（version）、`connectors.json`（描述） |
| 修改描述/示例 | `connector-meta.json`、`connectors.json`（保持一致） |
| 更换图标 | 替换 `icon.png`，确认 `connector-meta.json` 的 `icon` 字段指向正确 |
| 修改 MCP 配置 | `mcp.json`（url、timeout、type 等） |
| 重命名 Skill 文件 | 不允许重命名，文件名固定为 `SKILL.md` |

### 更新检查清单

- [ ] `connector-meta.json` 中 `version` 已递增
- [ ] `connector-meta.json` 与 `connectors.json` 的描述/示例一致
- [ ] `skills/SKILL.md` 的 frontmatter `version` 与 `connector-meta.json` 一致
- [ ] 图标文件存在且 `icon` 字段指向正确
- [ ] `mcp.json` 格式合法、地址可达
- [ ] JSON 文件通过格式校验（`jq .`）

---

## 三、提交前校验

```bash
# JSON 格式校验
jq . connectors/<connector-name>/connector-meta.json
jq . connectors/<connector-name>/mcp.json
jq . .codebuddy-connector/connectors.json

# 检查 source 与目录名一致
# 检查 connectors.json 中 id 与 source 一致
# 检查描述字段三处同步
```

---

## 四、CI/CD 说明

- 触发条件：`main` 分支 `push`
- 构建流程：打包整个仓库为 `dist/connectors-config.zip`
- 上传目标：海外 COS + 国内 COS（路径 `/connectors-config/`）
- 合入 main 后自动生效，无需手动部署

---

## 五、注意事项

1. `source` 字段是连接器与目录的映射键，修改需谨慎（会影响下游解析）。
2. 不要在连接器目录下放置与该连接器无关的文件。
3. Skill 文件中的敏感信息（token、密钥）不应硬编码。
4. 示例（examples）应贴近真实使用场景，便于用户理解连接器能力。
5. 每个连接器独立目录，避免跨目录耦合，便于独立维护与回滚。
