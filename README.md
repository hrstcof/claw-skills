# claw-skills

WorkBuddy 个人配置同步仓库 —— 用于跨设备恢复 WorkBuddy 的完整工作环境。

## 仓库用途

本仓库同步 `~/.workbuddy/` 目录的核心配置，支持在新电脑上快速恢复已配置好的 WorkBuddy 环境，包括身份设定、技能（Skills）、连接器（Connectors）、自动化任务等。

## 目录结构

```
~/.workbuddy/
├── IDENTITY.md          # AI 助手身份定义
├── SOUL.md             # AI 助手人格与行为准则
├── USER.md              # 用户信息档案
├── MEMORY.md            # 跨项目长期记忆（用户偏好与指令）
├── settings.json        # WorkBuddy 应用设置
├── mcp.json            # MCP 连接器配置
│
├── skills/             # 用户级自定义 Skills（优先级最高）
├── skills-marketplace/  # Skills 市场（已安装的第三方 Skills）
├── connectors/         # 连接器配置（不含凭证）
├── connectors-marketplace/  # 连接器市场
├── plugins/            # 插件配置
│
├── automations/        # 自动化任务配置（储存在 workbuddy.db）
├── sessions/           # 会话历史记录
├── tasks/              # 任务执行记录
├── teams/              # 团队协作记录
├── memory/             # 工作区记忆（按日期）
├── memery/             # 补充记忆目录
│
├── artifact-index/     # 产物索引
├── blobs/              # 二进制数据存储
├── file-history/       # 文件变更历史
├── traces/             # 执行追踪记录
├── logs/               # 运行日志
│
└── .gitignore         # 排除规则（敏感文件/临时文件）
```

## 核心配置文件说明

| 文件 | 用途 | 是否同步 |
|------|------|---------|
| `IDENTITY.md` | AI 助手名字、形象、风格 | ✅ 同步 |
| `SOUL.md` | AI 助手人格、行为边界、语气风格 | ✅ 同步 |
| `USER.md` | 用户信息（姓名、称呼、城市、备注） | ✅ 同步 |
| `MEMORY.md` | 跨项目长期记忆（用户偏好、规范、教训） | ✅ 同步 |
| `settings.json` | WorkBuddy 应用设置 | ✅ 同步 |
| `mcp.json` | MCP 连接器配置 | ✅ 同步 |
| `user-state.json` | 用户状态 | ✅ 同步 |
| `workspace-state.json` | 工作区状态 | ❌ 不同步 |
| `argv.json` | 启动参数 | ❌ 不同步 |

## Skills 列表（用户级）

以下 Skills 位于 `skills/` 目录，在**所有项目**中可用：

| Skill | 功能说明 |
|-------|---------|
| `agently-mail` | 邮件操作（发送/回复/搜索/附件） |
| `browser-automation` | 浏览器自动化（CDP 方案优先） |
| `cdp-browser-extract` | 通过 CDP 提取已登录浏览器数据 |
| `excel-formula` | Excel 公式生成与调试（中英双语） |
| `file-manager` | 批量文件操作、智能分类、重复文件清理 |
| `find-the-book` | 图书搜索与获取 |
| `folo-cli` | Folo RSS 订阅管理 |
| `frontend-design` | 高质量前端界面生成 |
| `ima-skills` | IMA 知识库与笔记管理 |
| `local-whisper` | 本地语音转文字（faster-whisper） |
| `md-to-pdf` | Markdown 转 PDF |
| `meeting-minutes-pro` | 会议纪要生成 |
| `ppt-master` | SVG 内容生成并导出 PPT |
| `prompt-reverse-skill` | 图片反推 AI 生成提示词 |
| `reverse-image-search` | 以图搜图 |
| `self-improvement` | 自我反思与持续改进 |
| `tencent-meeting-skill` | 腾讯会议管理 |
| `video-fetch-download` | 视频下载（yt-dlp + aria2c） |
| `web-search` | 网页搜索 |
| `workbuddy-products` | WorkBuddy 产物管理 |
| `wps` | WPS Office 工作流 |
| `yt-dlp-downloader` | YouTube 视频下载 |
| `美团生活助手` | 麦当劳/美团优惠券领取 |
| `金山文档` | 金山文档 Kdocs API 操作 |

## 连接器（Connectors）

已配置的连接器（不含敏感凭证，token 需在新电脑上重新授权）：

- **GitHub** — GitHub MCP 连接器（已连接）
- **金山文档（kdocs）** — 金山文档云文档操作（已连接）
- **乐享知识库（lexiang）** — 腾讯乐享知识库（已连接）
- **企业微信（wecom）** — 企业微信 MCP 连接器（已连接）
- **ima 知识库（ima-mcp）** — IMA OpenAPI 知识库操作（已连接）

> ⚠️ **注意**：连接器 Token / 凭证存储在 `connectors/*/.credentials.json`，已通过 `.gitignore` 排除，**不会上传至本仓库**。在新电脑上需要重新授权。

## 新电脑恢复步骤

```bash
# 1. 安装 WorkBuddy（全新安装）

# 2. 克隆本仓库到 ~/.workbuddy
git clone https://gitee.com/hrsto/claw-skills.git ~/.workbuddy

# 3. 重启 WorkBuddy，身份、Skills、配置全部恢复

# 4. 重新连接各连接器（GitHub、金山文档、乐享等），授权获取新 Token
```

## .gitignore 规则说明

以下文件/目录**不会**被同步到本仓库：

| 规则 | 说明 |
|------|------|
| `connectors/*/.credentials.json` | 连接器 Token / 凭证（敏感） |
| `app/` | 浏览器会话数据（Cookies/Token，机器相关） |
| `workbuddy.db-wal` / `workbuddy.db-shm` | 数据库临时文件 |
| `*.env` / `.env.*` | 环境变量文件 |
| `credentials.json` / `secrets.json` | 敏感信息文件 |
| `argv.json` / `workspace-state.json` | 工作区特定文件 |

## 同步命令

在现有电脑上更新仓库：

```bash
cd ~/.workbuddy

# 排除敏感文件后添加所有变更
git add --all -- ':!app' ':!*/.credentials.json' ':!*.credentials.json'

# 提交并推送
git commit -m "Sync WorkBuddy config update - YYYY-MM-DD"
git push
```

## 注意事项

1. **敏感凭证不入库** —— Token、密码、Cookies 均通过 `.gitignore` 排除
2. **新电脑需重新授权连接器** —— 克隆后需重新连接 GitHub、金山文档等并授权
3. **`app/` 目录不含工作成果** —— 仅含浏览器会话缓存，排除不影响功能
4. **数据库文件部分同步** —— `workbuddy.db` 已同步，但 WAL 临时文件已排除

## 相关链接

- 仓库地址：https://gitee.com/hrsto/claw-skills
- WorkBuddy 官网：https://www.workbuddy.cn
- 问题反馈：通过 WorkBuddy 内置反馈通道
