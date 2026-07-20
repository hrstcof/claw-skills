---
name: conv-search
description: 本地对话语料检索器。当 conversation_search（云端对话搜索）不可用/索引冻结，或任何需要读取历史会话正文做复盘、self-improving、周回顾、跨会话经验提炼时，直接解析本地 ~/.workbuddy/projects/**/*.jsonl 语料。触发词：检索历史对话、复盘今天工作、self-improving、找某天我聊过什么、本地对话索引、conversation_search 失效。
---

# conv-search — 本地对话语料检索器

## 背景与解决的问题

WorkBuddy 的 `conversation_search` 工具是**云端索引**，曾于 2026-06-29 会话碎片修复后冻结（返回 0 命中），导致无法检索近期对话。

**关键事实（2026-07-10 确认）**：对话正文其实**完整镜像在本地**，路径为：

```
~/.workbuddy/projects/<workspace>/<sessionId>.jsonl
```

- 每个工作区一个目录（目录名形如 `c-Users-hrstc-WorkBuddy-每日 self-improving`），目录内每个会话一个 `.jsonl`。
- 实测规模：442 个文件、约 12,000+ 条 user/assistant 消息（含 reasoning 共 35,994 条），跨度 2026-04-28 → 至今。
- **完整覆盖云端索引冻结窗口**：06-29 至当下每天都有本地落盘。
- 记录字段：`type`(message/reasoning/...)、`role`(user/assistant)、`timestamp`(Unix 毫秒)、`content`、`sessionId`、`cwd`。
  - user 的 `content` 是 `[{type:'input_text',text:'...'}]` 的 JSON 串；assistant 多为纯文本；reasoning 类型含 `content`/`rawContent`。

> 结论：**任何复盘/self-improving 任务一律用本 skill 读本地 jsonl，不要依赖 conversation_search**。云端索引冻结对本地复盘无影响。

## 用法

脚本：`conv_local.py`（纯标准库，无需安装依赖，任意 python3 可运行）。

```bash
# 1) 列出某天的所有会话（含首条 user 输入、消息数、时间跨度）
python conv_local.py --mode sessions --date 2026-07-10

# 2) 关键词检索（可限定时间窗与角色）
python conv_local.py --kw "LabelLLM" --since 2026-07-08 --until 2026-07-10 --limit 20
python conv_local.py --kw "每日待办" --roles user

# 3) 导出某个会话的完整转录（user/assistant 交替）
python conv_local.py --mode session --session <sessionId>
```

### 参数
- `--base`：语料根目录，默认 `~/.workbuddy/projects`（Windows 默认 `C:\Users\hrstc\.workbuddy\projects`）
- `--date` / `--since` / `--until`：按 UTC 日期过滤（YYYY-MM-DD）
- `--kw`：关键词（大小写不敏感，匹配 message 正文）
- `--roles`：逗号分隔过滤，如 `user,assistant`
- `--mode`：`sessions`（按会话分组列表）/ `session`（导出单会话）/ 默认（关键词搜索）
- `--session`：配合 `--mode session` 指定会话 ID
- `--limit`：搜索返回条数上限

## self-improving / 复盘集成要点

1. 用 `--mode sessions --date <今天>` 拿到当天所有会话清单。
2. 对重点会话用 `--mode session --session <id>` 读取完整 user 提问与 assistant 结论。
3. 从真实正文中提炼：重要决策、踩坑经验、可复用工作流、需纠正的错误。
4. 将值得沉淀的内容写入 `~/.workbuddy/MEMORY.md`（跨项目）或项目 `.workbuddy/memory/MEMORY.md`。
5. **绝不**用 conversation_search 的"命中/未命中"来判断"有无新工作"——以本地 jsonl 为准。

## 注意事项
- 用户首条消息 `content` 常带 `<system-reminder>` 注入前缀与 `<user_query>` 包裹，提取真实提问时按 `<user_query>` 切片即可。
- 时间戳为 Unix 毫秒，注意时区（脚本统一按 UTC 解析；如需本地时区展示自行转换）。
- 该语料含用户全部对话历史，属敏感数据；仅本地读取，禁止外传。
