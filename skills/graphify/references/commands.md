---
name: graphify-commands
description: "graphify 完整命令参考与全部 flag 说明（build/extract、query/path/explain、cluster-only、label、export、mcp、add、update、watch、prs、merge-graphs、global、hook）。供 graphify skill 在需要精确命令或 flag 时按需加载。"
---

# graphify 完整命令参考

> 来源：`Graphify-Labs/graphify` README 与源码（`pyproject.toml`、`__main__.py`）。CLI 命令为 `graphify`，PyPI 包为 `graphifyy`。

## 0. 安装 / 注册

| 命令 | 作用 |
|------|------|
| `uv tool install "graphifyy[chinese]"` | 安装 CLI（推荐，隔离环境）；`[chinese]` 为中文查询分词 |
| `pipx install graphifyy` | 备选安装 |
| `python -m pip install graphifyy` | 备选（注意 PATH 与运行时 Python 一致性） |
| `graphify --version` | 打印版本 |
| 若命令找不到 | `uv tool run --from graphifyy graphify <args>` |

## 1. 构建 / 抽取（核心）

| 命令 | 说明 |
|------|------|
| `graphify extract .` | 对当前目录跑全流水线（代码=离线；文档需后端） |
| `graphify extract <path>` | 对指定路径；产物写到 `<path>/graphify-out/` |
| `graphify extract <path> --mode deep` | 更激进的关系抽取，更多 INFERRED 边 |
| `graphify extract <path> --update` | 仅重新抽取新增/变更文件（增量） |
| `graphify extract <path> --directed` | 构建有向图（保留 source→target 方向） |
| `graphify extract <path> --no-viz` | 跳过 HTML，只产 JSON + 报告 |
| `graphify extract <path> --html` | 生成 HTML（默认即生成，no-op） |
| `graphify extract <path> --svg` | 同时导出 graph.svg |
| `graphify extract <path> --graphml` | 导出 graph.graphml（Gephi/yEd） |
| `graphify extract <path> --neo4j` | 生成 cypher.txt（Neo4j） |
| `graphify extract <path> --neo4j-push bolt://localhost:7687` | 直接推送到 Neo4j |
| `graphify extract <path> --falkordb` | 生成 cypher.txt（FalkorDB） |
| `graphify extract <path> --falkordb-push falkordb://localhost:6379` | 直接推送到 FalkorDB |
| `graphify extract <path> --mcp` | 启动 MCP stdio 服务器 |
| `graphify extract <path> --watch` | 监听目录，文件变更自动重建（代码变更无需 LLM） |
| `graphify extract <path> --wiki` | 生成可被 agent 爬取的 wiki（index.md + 每社区一篇） |
| `graphify extract <path> --obsidian [--obsidian-dir DIR]` | 生成 Obsidian vault |
| `graphify extract <path> --whisper-model medium` | 音视频用更大 Whisper 模型提升转写精度 |

### 1a. 语义抽取后端（文档/PDF/图片/音视频需要）

| 命令 | 说明 |
|------|------|
| `graphify extract ./docs --backend gemini` | Gemini 后端（需 `GEMINI_API_KEY`/`GOOGLE_API_KEY`） |
| `graphify extract ./docs --backend openai` | OpenAI 兼容（需 `OPENAI_API_KEY`/`OPENAI_BASE_URL`） |
| `graphify extract ./docs --backend claude` | Anthropic（需 `ANTHROPIC_API_KEY`） |
| `graphify extract ./docs --backend kimi` | Kimi（需 `MOONSHOT_API_KEY`） |
| `graphify extract ./docs --backend deepseek` | DeepSeek（需 `DEEPSEEK_API_KEY`） |
| `graphify extract ./docs --backend ollama` | 本地 Ollama（`OLLAMA_BASE_URL`，无需 Key） |
| `graphify extract ./docs --backend bedrock` | AWS Bedrock（IAM，无 Key） |
| `graphify extract ./docs --backend claude-cli` | 走 Claude Code CLI（用你的 Claude 订阅，无 Key） |
| `graphify extract ./docs --backend azure` | Azure OpenAI（`AZURE_OPENAI_API_KEY`+`ENDPOINT`） |
| `graphify extract ./docs --model gpt-4o` | 覆盖模型名 |
| `graphify extract ./docs --token-budget 30000` | 更小的语义分块（本地/小模型） |
| `graphify extract ./docs --max-concurrency 2` | 更少并行 LLM 调用 |
| `graphify extract ./docs --api-timeout 900` | 更长 HTTP 超时 |
| `graphify extract ./docs --dedup-llm` | 用 LLM 对模糊实体对做仲裁 |
| `graphify extract ./docs --no-cluster` | 仅原始抽取，跳过聚类 |
| `graphify extract ./docs --timing` | 打印各阶段耗时 |
| `graphify extract ./docs --force` | 即使新图节点更少也覆盖（重构后清理幽灵重复） |
| `graphify extract ./docs --google-workspace` | 用 gws 导出 Google Workspace 文件 |

> 纯代码语料不触发语义抽取，以上后端参数通常不需要。

## 2. 查询图谱（graph.json 存在时优先）

| 命令 | 说明 |
|------|------|
| `graphify query "问题"` | BFS 广域上下文回答 |
| `graphify query "问题" --dfs` | DFS 追踪特定路径 |
| `graphify query "问题" --budget 1500` | 限制返回 token 上限 |
| `graphify query "问题" --graph graphify-out/graph.json` | 指定图位置 |
| `graphify path "A" "B"` | A→B 最短路径（跳数 + 每跳关系） |
| `graphify explain "NODE"` | 节点自然语言解释（源文件/行、社区、度数、连接） |

## 3. 聚类 / 标签

| 命令 | 说明 |
|------|------|
| `graphify cluster-only <path>` | 仅重跑聚类（不重新抽取） |
| `graphify cluster-only <path> --graph P.json` | 对指定图重聚类 |
| `graphify cluster-only <path> --resolution 1.5` | 更细/更多社区 |
| `graphify cluster-only <path> --exclude-hubs 99` | 抑制 p99 度数节点进 God Node 排名 |
| `graphify cluster-only <path> --no-label` | 保留 `Community N` 占位名 |
| `graphify cluster-only <path> --backend gemini` | 社区命名后端 |
| `graphify label <path> [--backend X --model Y]` | 按需重命名社区 |

## 4. 导出

| 命令 | 说明 |
|------|------|
| `graphify export html` | 生成/刷新 graph.html（>5000 节点自动聚合） |
| `graphify export callflow-html [--max-sections 8] [--output docs/arch.html]` | 架构/调用流 Mermaid HTML |
| `graphify export obsidian [--dir DIR]` | Obsidian vault |
| `graphify export wiki` | agent 可爬取 wiki |
| `graphify export svg` | graph.svg |
| `graphify export graphml` | graph.graphml |
| `graphify export neo4j` / `export falkordb` | cypher.txt |

## 5. MCP 服务器（`graphify.serve`）

```bash
python -m graphify.serve graphify-out/graph.json                      # stdio（每开发者一个）
python -m graphify.serve graphify-out/graph.json --transport http --port 8080
python -m graphify.serve graphify-out/graph.json --transport http --host 0.0.0.0 --api-key "$SECRET"
```

| Flag | 默认 | 作用 |
|------|------|------|
| `--transport {stdio,http}` | `stdio` | 传输方式 |
| `--host` | `127.0.0.1` | HTTP 绑定主机 |
| `--port` | `8080` | HTTP 端口 |
| `--api-key` | `GRAPHIFY_API_KEY` 环境变量 | Bearer 校验 |
| `--path` | `/mcp` | HTTP 挂载路径 |
| `--stateless` | off | 无会话状态（负载均衡/CI） |
| `--session-timeout` | `3600` | 空闲回收秒数（`0` 关闭） |

暴露工具：`query_graph`、`get_node`、`get_neighbors`、`shortest_path`、`list_prs`、`get_pr_impact`、`triage_prs`。

## 6. 仓库 / 内容获取

| 命令 | 说明 |
|------|------|
| `graphify clone https://github.com/<owner>/<repo>` | 克隆并构建 |
| `graphify add <url>` | 抓取 URL 存入 ./raw 并更新图 |
| `graphify add <url> --author "Name" --contributor "Name"` | 标注作者/贡献者 |
| `graphify merge-graphs a.json b.json --out merged.json` | 合并两张图 |
| `graphify update <path>` | 增量重建 |
| `graphify check-update <path>` / `update <path> --no-cluster` / `--force` | 更新变体 |

## 7. PR 看板

| 命令 | 说明 |
|------|------|
| `graphify prs` | PR 看板（CI/评审/worktree/图影响） |
| `graphify prs 42` | PR #42 深度分析 |
| `graphify prs --triage` | AI 排序评审队列（自动探测后端） |
| `graphify prs --worktrees` | worktree→branch→PR 映射 |
| `graphify prs --conflicts` | 共享社区的 PR（合并顺序风险） |
| `graphify prs --base main` | 过滤目标分支 |
| `graphify prs --repo owner/repo` | 指定仓库 |

## 8. 全局图 / 钩子 / 卸载

| 命令 | 说明 |
|------|------|
| `graphify global add graphify-out/graph.json --as myrepo` | 注册项目图到跨项目全局图 |
| `graphify global remove myrepo` / `list` / `path` | 全局图管理 |
| `graphify hook install` / `uninstall` / `status` | git post-commit/post-checkout 钩子 |
| `graphify uninstall [--purge]` | 卸载所有平台集成（`--purge` 删 graphify-out/） |

## 9. 跨项目 / 团队

- `graphify-out/` 建议提交进 git，团队直接读图；`graphify-out/cost.json` 应加进 `.gitignore`。
- `graphify hook install` 会配置 git merge driver，并行提交的图自动 union-merge，不产生冲突标记。
- `.graphifyignore` 语法同 `.gitignore`（含 `!` 取反）；`.gitignore` 被自动尊重，两者合并时 `.graphifyignore` 优先生效。

## 10. 环境变量（仅 headless 语义抽取需要）

`ANTHROPIC_API_KEY` / `GEMINI_API_KEY` / `OPENAI_API_KEY` / `DEEPSEEK_API_KEY` / `MOONSHOT_API_KEY` / `OLLAMA_BASE_URL` / `AZURE_OPENAI_*` / `AWS_*`；以及 `GRAPHIFY_MAX_WORKERS`、`GRAPHIFY_MAX_OUTPUT_TOKENS`、`GRAPHIFY_API_TIMEOUT`、`GRAPHIFY_FORCE`、`GRAPHIFY_MAX_GRAPH_BYTES`、`GRAPHIFY_QUERY_LOG_DISABLE` 等。代码本地解析不需要任何环境变量。

## 11. 隐私要点

- 代码文件：本地 tree-sitter 解析，数据不出本机；纯代码语料完全离线。
- 音视频：faster-whisper 本地转写。
- 文档/PDF/图片：经 LLM 语义抽取（headless 需配置后端 Key，或在 IDE 内用运行环境模型）。
- 无遥测、无分析；查询日志默认写入 `~/.cache/graphify-queries.log`（可 `GRAPHIFY_QUERY_LOG_DISABLE=1` 关闭）。
