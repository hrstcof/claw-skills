# claw-skills

WorkBuddy 个人配置同步仓库 —— 用于跨设备恢复 WorkBuddy 的完整工作环境。

> 仓库地址：<https://gitee.com/hrstcof/claw-skills>
> 同步目录：`~/.workbuddy/`（即本仓库根目录）

---

## 一、仓库用途

本仓库同步 `~/.workbuddy/` 目录的**核心配置**，支持在新电脑上快速恢复已配置好的 WorkBuddy 环境，包括：

- 身份与记忆设定（`IDENTITY.md` / `SOUL.md` / `USER.md` / `MEMORY.md`）
- 用户级与市场的技能（Skills）
- 连接器配置（Connectors，不含凭证）
- 自动化任务、会话历史、知识库正文等

---

## 二、目录结构（当前已同步部分）

```
~/.workbuddy/
├── IDENTITY.md / SOUL.md / USER.md / MEMORY.md   # 身份与长期记忆（✅ 同步）
├── settings.json / mcp.json / user-state.json    # 应用与连接器配置（✅ 同步）
├── workbuddy.db                                 # 自动化/任务状态库（✅ 同步）
│
├── skills/                  # 用户级自定义 Skills（✅ 同步，约 55 个）
├── skills-marketplace/      # Skills 市场（已安装第三方，✅ 同步）
├── connectors/              # 连接器配置（✅ 同步，不含凭证）
├── connectors-marketplace/  # 连接器市场配置（✅ 同步）
├── plugins/                 # 插件配置（✅ 同步）
│
├── automations/             # 自动化任务配置
├── sessions/                # 会话历史
├── tasks/ / teams/          # 任务 / 团队协作记录
├── memory/ / memery/        # 工作区记忆（按日期）
├── wiki-knowledge/wiki/     # 知识库正文（✅ 同步，16 篇）
│
├── artifact-index/ / blobs/ / file-history/ / traces/ / logs/
└── .gitignore               # 排除规则（敏感/大文件/临时文件）
```

> **已排除（不入库）**：`app/`（浏览器会话）、`wiki-knowledge/raw/`（1.3GB 公司原始材料）、`binaries/`（node/python 大二进制）、`vendor/`（第三方依赖，安装时自动重拉）、`connectors/*/.credentials.json`（凭证）、`workbuddy.db-wal/shm` 及 `*.db-wal/shm`（DB 临时文件）、`traces/` `projects/` `blobs/` `file-history/` `shell-snapshots/` `logs/` `sessions/`（运行时执行产物，非环境配置、持续膨胀）、`*.env`、`credentials.json`、`*.log` 等。
>
> 📌 **2026-08-26 精简同步**：因 `size-pack` 达 553MB、Gitee 远端将超 1024MB 硬上限，已将运行时产物与 `vendor/` 移出同步范围。仓库仅保留「恢复已配置环境」所需的身份/技能/连接器/插件/自动化/配置，远端体积由约 1106MB 预期降至 925MB。

---

## 三、核心配置文件

| 文件 | 用途 | 同步 |
|------|------|------|
| `IDENTITY.md` | AI 助手名字、形象、风格 | ✅ |
| `SOUL.md` | AI 助手人格、行为边界、语气 | ✅ |
| `USER.md` | 用户信息档案 | ✅ |
| `MEMORY.md` | 跨项目长期记忆（偏好/规范/教训） | ✅ |
| `settings.json` | WorkBuddy 应用设置 | ✅ |
| `mcp.json` | MCP 连接器配置 | ✅ |
| `user-state.json` | 用户状态 | ✅ |
| `workbuddy.db` | 自动化/任务状态库 | ✅ |
| `workspace-state.json` | 工作区状态 | ❌ |
| `argv.json` | 启动参数 | ❌ |
| `connectors/*/.credentials.json` | 连接器 Token / 凭证 | ❌（敏感） |

---

## 四、用户级 Skills（位于 `skills/`，所有项目可用）

当前约 55 个，按用途分类：

**文档与办公**
- `docx` — Word 文档读取/生成/编辑
- `ppt-master` — SVG 内容生成并导出 PPT
- `nano-pdf` — PDF 自然语言编辑
- `mineru-document-extractor` / `mineru-setup` — MinerU 文档抽取与配置
- `gb9704-docx-gen` — GB/T 9704 公文生成
- `gb9704-docx-review` — GB/T 9704 公文合规审稿
- `tencent-docs` — 腾讯文档个人版
- `tencent-esign-contract` — 腾讯电子签合同
- `kdocs` — 金山文档
- `wps-knowledgebase` — WPS/金山知识库

**浏览器与网页**
- `browser-automation` — 浏览器自动化（CDP 方案）
- `browser-skill` — 已登录浏览器自动化
- `cdp-browser-extract` — CDP 提取已登录浏览器数据
- `web-search` — 网页搜索
- `tavily` — Tavily AI 搜索
- `tencentmap-map-assistant` — 腾讯地图助手

**知识与笔记**
- `ima-skills` — IMA 知识库与笔记
- `llm-wiki` — 个人知识库（wiki）
- `graphify` — 代码/文档知识图谱
- `conv-search` — 本地对话语料检索
- `weread-skills` — 微信读书
- `folo-cli` — Folo RSS 订阅管理

**媒体与前端**
- `local-whisper` — 本地语音转文字
- `video-fetch-download` — 视频下载（yt-dlp + aria2c）
- `prompt-reverse-skill` — 图片反推 AI 提示词
- `reverse-image-search` — 以图搜图
- `frontend-design` — 高质量前端界面生成
- `frontend-dev` — 全栈前端开发

**生产力与协作**
- `meeting-minutes-pro` — 会议纪要生成
- `tencent-meeting-skill` — 腾讯会议管理
- `wecom-unified` — 企业微信 CLI 套件
- `haina-shopping-assistant` — 海纳购物管家
- `mcdonald-assistant` — 麦当劳点餐助手
- `美团生活助手` — 美团优惠券领取
- `xiaoheihe-favorites` — 小黑盒收藏整理

**开发与研究**
- `excel-formula` — Excel 公式生成与调试
- `docker-deploy-cn` — 国内网络 Docker 部署
- `github-trending-cn` — GitHub Trending 监控
- `deep-research` — 结构化深度调研
- `aihot` — AI 资讯/热点聚合
- `file-manager` — 批量文件操作/分类/去重
- `find-the-book` — 图书搜索与获取
- `cangjie-skill` — 拆书蒸馏为技能
- `proactive-agent` — 主动式智能体
- `superpowers` — 工程技能集（规划/调试/测试等）
- `unclecheng-reduce-ai-perception-v2` — 去 AI 味润色
- `workbuddy-asset-migration` — 跨版本资产迁移
- `nvidia-glm5-skill` — NVIDIA GLM-5.2 调用
- `skill_2053082894098632704` — 链接/文件摘要

> 完整列表见 `skills/` 目录；更多第三方技能位于 `skills-marketplace/`。

---

## 五、连接器（Connectors）

连接器**配置**已同步（含 `mcp.json` 与 `connectors-marketplace/connectors/` 下的定义），但 **Token / 凭证不入库**，需在新电脑重新授权。

常用已配置连接器（完整列表见 `connectors-marketplace/connectors/`，共约 75 个）：

- **GitHub** — 代码仓库操作
- **金山文档（kdocs）** — 金山云文档
- **乐享知识库（lexiang）** — 腾讯乐享
- **企业微信（wecom）** — 企业微信 MCP
- **IMA 知识库（ima-mcp）** — IMA OpenAPI
- **腾讯文档（tencent-docs）** — 腾讯文档
- **腾讯会议（tmeet）** — 会议管理
- **飞书 / 钉钉 / 网易邮箱 / QQ邮箱** 等

> ⚠️ 凭证文件 `connectors/*/.credentials.json` 已被 `.gitignore` 排除，**绝不上传**。克隆后需对每个连接器重新授权以获取新 Token。

---

## 六、新电脑恢复步骤

```bash
# 1. 安装 WorkBuddy（全新安装）

# 2. 克隆本仓库到 ~/.workbuddy（覆盖默认目录）
git clone https://gitee.com/hrstcof/claw-skills.git ~/.workbuddy

# 3. 重启 WorkBuddy —— 身份、Skills、配置全部恢复

# 4. 重新连接各连接器（GitHub、金山文档、乐享、企业微信等），授权获取新 Token
```

> 若本机 `~/.workbuddy` 已有内容，先备份再克隆，或用 `git reset --hard origin/master` 对齐（见第八节）。

---

## 七、本地同步命令（更新配置）

```bash
cd ~/.workbuddy

# 排除敏感/大文件后添加所有变更（已验证可用）
git add --all -- ':!app' ':!*/.credentials.json' ':!*.credentials.json' \
               ':!workbuddy.db-wal' ':!workbuddy.db-shm'

# 提交并推送到 master
git commit -m "Sync WorkBuddy config update - $(date +%F)"
git push origin master
```

---

## 八、历史与容量说明（重要）

### 8.1 容量现状
- 本地 `.git` 约 **430 MB**；Gitee 远程仓库约 **896 MB**（含工作树检出，Gitee 同时存裸仓库+检出副本）。
- Gitee 单仓库硬上限 **1024 MB**，单文件硬上限 **100 MB**。当前已用约 87.5%，**合规但偏紧**，后续增量需留意余量。

### 8.2 历史已改写（force-push）
- 2026-07-31 因曾误入库 1.3GB 公司原始材料（`wiki-knowledge/raw/`）与 174MB 的 `workbuddy.db-wal`，触发 Gitee 配额超限。
- 已通过 `git filter-branch` + `git reset --mixed` + `git repack -A -d` + `git prune` 清除大文件历史，`.git` 由 1.5GB 降至 430MB，并完成 force-push。
- **因此历史已分叉**：本仓库之外的旧克隆会出现 non-fast-forward，请改为：

```bash
# 在其他已克隆的副本上对齐（会丢弃本地未推送的提交）
git fetch origin
git reset --hard origin/master
# 或重新克隆
git clone https://gitee.com/hrstcof/claw-skills.git ~/.workbuddy
```

### 8.3 防再误传
`.gitignore` 已固化以下排除规则，避免重蹈覆辙：

| 规则 | 说明 |
|------|------|
| `connectors/*/.credentials.json` | 连接器 Token / 凭证（敏感） |
| `app/` | 浏览器会话数据（Cookies/Token，机器相关） |
| `wiki-knowledge/raw/` | 大型二进制原材料（1.3GB 公司 zip/mp4/pdf） |
| `binaries/` | node/python 大二进制运行环境 |
| `workbuddy.db-wal` / `workbuddy.db-shm` | 数据库临时文件 |
| `*.env` / `.env.*` | 环境变量文件 |
| `credentials.json` / `secrets.json` / `token*` | 敏感信息 |
| `argv.json` / `workspace-state.json` | 工作区特定文件 |

---

## 九、注意事项

1. **敏感凭证不入库** —— Token、密码、Cookies 均通过 `.gitignore` 排除。
2. **新电脑需重新授权连接器** —— 克隆后需重新连接并授权。
3. **`app/` 不含工作成果** —— 仅浏览器会话缓存，排除不影响功能。
4. **知识库正文保留、原材料排除** —— `wiki-knowledge/wiki/` 已同步，`raw/` 已排除。
5. **容量偏紧** —— 远程约 896MB / 上限 1024MB，避免再提交大文件。

---

## 十、相关链接

- 仓库地址：<https://gitee.com/hrstcof/claw-skills>
- WorkBuddy 官网：<https://www.workbuddy.cn>
- 问题反馈：通过 WorkBuddy 内置反馈通道
