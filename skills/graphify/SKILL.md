---
name: graphify
description: "当用户想把代码库、项目、文档、PDF、图片或视频转换为可查询的知识图谱，或想查询架构、追踪依赖关系、解释某个概念时调用。将任意文件夹映射为带社区检测与置信度标注（EXTRACTED/INFERRED/AMBIGUOUS）的知识图谱，支持 query / path / explain 三种图谱查询，并导出交互式 HTML、GRAPH_REPORT.md 与 graph.json。底层工具为 PyPI 包 graphifyy（CLI 命令 graphify），代码解析本地完成、零 API 调用。"
---

# graphify —— 把任意项目变成可查询的知识图谱

graphify 是一个 CLI 工具（PyPI 包名 `graphifyy`，命令 `graphify`），把代码、文档、PDF、图片、视频映射成一张**真实的关系图谱**（不是向量索引），然后用 `query` / `path` / `explain` 代替“翻文件 + grep”来回答问题。

## 核心特性（务必向用户准确传达）

- **代码本地解析，零 API 调用**：代码用 tree-sitter AST 在本地抽取 `calls` / `imports` / `inherits` / `mixes_in` 等关系，覆盖 ~36 种语言。纯代码语料（`graphify extract .` 跑一个仓库）**完全离线、不需要任何 API Key**。
- **每条边都有信任标签**：`EXTRACTED`（源码中显式存在）、`INFERRED`（graphify 推断，带 0.0–1.0 的 confidence_score）、`AMBIGUOUS`（不确定，需在报告里人工复核）。永远能区分“读到的”和“猜的”。
- **不是向量库**：构建的是可遍历的真实图。可以问问题、追踪两个概念间的路径、或解释单个概念。
- **社区检测（Leiden）**：自动把图分成子系统并命名，无需向量/embedding。
- **多格式**：代码、Markdown/文档、PDF、Office、图片、音视频、YouTube/URL、SQL schema、MCP 配置、包清单等。

## 何时使用

- “把这个项目/代码库变成知识图谱”、“帮我梳理一下架构”
- “X 和 Y 之间是怎么连起来的”、“追踪 X 到 Y 的调用链”
- “解释一下 X 是什么、谁调用了它”
- “别 grep 了，直接从图谱里查……”
- 当 `graphify-out/graph.json` 已存在时，任何关于该代码库的自然语言问题都应**优先当作 graphify 查询**处理。

## 安装（只需一次）

```bash
# 推荐：用 uv 隔离安装（Windows 上也适用）
uv tool install "graphifyy[chinese]"      # [chinese] 提供中文查询分词（jieba）；纯代码场景可省略

# 备选：pipx / pip
pipx install graphifyy
# 或：python -m pip install graphifyy

# 验证
graphify --version
# 若提示命令找不到，用：uv tool run --from graphifyy graphify --version
```

> Windows 注意：PowerShell 中命令不要加前导 `/`，直接用 `graphify .`。

## 标准工作流（WorkBuddy 直接执行 Bash）

### 1) 构建图谱（全流水线）

```bash
# 对当前目录构建（纯代码语料 = 离线，无需 Key）
graphify extract .

# 对指定路径构建
graphify extract ./src

# 更彻底的抽取（更多 INFERRED 边）
graphify extract ./src --mode deep

# 仅抽取变更文件（增量）
graphify extract ./src --update

# 保留边方向（有向图）
graphify extract ./src --directed

# 跳过 HTML 可视化，只要 JSON + 报告
graphify extract ./src --no-viz
```

构建完成后，产物在 `<被扫描路径>/graphify-out/`：

```
graphify-out/
├── graph.html       # 交互式图谱：可点节点、搜索、按社区过滤（浏览器打开）
├── GRAPH_REPORT.md  # 审计式报告：God Nodes / 意外连接 / 建议问题 / 置信度
├── graph.json       # 完整图谱（NetworkX node-link 格式），可重复查询
├── cache/           # SHA256 内容缓存，未变更文件跳过重新抽取
└── cost.json        # token 消耗统计（仅语义抽取时非空）
```

> 如果语料里**只有代码**，`graphify extract` 会跳过语义抽取，零 token 消耗。若包含文档/PDF/图片，graphify 会尝试用 `GEMINI_API_KEY`/`GOOGLE_API_KEY`（若已设置）或回退到运行环境本身作为 LLM；**不要主动索要 API Key**，纯代码场景本就不需要。

### 2) 查询图谱（优先路径）

**如果 `graphify-out/graph.json` 已存在**，用户问的是关于该代码库的问题（如“X 是怎么工作的？”、“谁调用了 Y？”、“追踪 Z 的数据流？”），**直接查询，不要重建**：

```bash
graphify query "FastAPI 的路由是怎么注册的？"
graphify query "认证流程是怎么连到数据库的？" --dfs --budget 1500
graphify path "APIRouter" "ModelField"        # 两概念间最短路径（跳数）
graphify explain "RateLimiter"                # 单个节点的自然语言解释
```

- `query`：BFS 广域上下文（默认）；`--dfs` 追踪特定路径；`--budget N` 限制返回 token。
- `path A B`：输出 A→B 的最短跳数路径，每条边标关系与方向。
- `explain NODE`：给出该节点的源文件/行号、所属社区、度数，以及连接列表（区分 EXTRACTED/INFERRED）。

### 3) 重聚类 / 标签（不重新抽取）

```bash
graphify cluster-only ./src                       # 仅重跑聚类
graphify cluster-only ./src --resolution 1.5      # 更细的社区
graphify cluster-only ./src --exclude-hubs 99     # 抑制工具型超级枢纽进 God Node 排名
graphify label ./src --backend openai --model gpt-4o   # 用指定后端重命名社区
```

### 4) 导出与集成

```bash
graphify export html              # 生成/刷新 graph.html（>5000 节点自动聚合）
graphify export callflow-html     # 架构/调用流 Mermaid HTML
graphify export obsidian          # 生成 Obsidian  vault
graphify export svg               # 导出 graph.svg
graphify export graphml           # 导出 graph.graphml（Gephi / yEd）
graphify export neo4j             # 生成 cypher.txt（Neo4j）
graphify export falkordb          # 生成 cypher.txt（FalkorDB）

# MCP 服务器：把图谱暴露给任意支持 MCP 的客户端（结构化访问 query_graph / get_node / shortest_path 等）
python -m graphify.serve graphify-out/graph.json                 # stdio
python -m graphify.serve graphify-out/graph.json --transport http --port 8080   # HTTP（团队共享）
```

### 5) 其他实用命令

```bash
graphify add https://arxiv.org/abs/1706.03762   # 抓取论文并加入语料
graphify add <youtube-url>                       # 转录视频并加入语料
graphify update ./src                            # 增量重建（仅变更文件）
graphify watch ./src                             # 监听文件变化，自动重建（代码变更无需 LLM）
graphify merge-graphs a.json b.json --out merged.json   # 合并两张图
graphify clone https://github.com/karpathy/nanoGPT      # 克隆仓库再构建
graphify prs                                     # PR 看板：CI / 评审 / worktree / 图影响
graphify hook install                            # 安装 git post-commit 钩子，提交后自动重建
graphify uninstall                              # 卸载所有平台集成（--purge 同时删 graphify-out/）
```

## 诚实性规则（必须遵守）

- 绝不捏造边。不确定就用 `AMBIGUOUS`。
- 报告里永远展示 token 消耗与社区内聚（cohesion）原始分数，不要藏在符号后面。
- 图谱节点 > 5000 时，不要直接生成 HTML 可视化而不先警告用户（可改用 `--no-viz` + `query`）。
- 同源语料若 `total_files == 0`，直接告知“在 [path] 未发现支持的文件类型”，不要继续。

## 进阶与权威参考

- 完整命令参考与全部 flag：`references/commands.md`（本 skill 附带）。
- 官方文档：https://github.com/Graphify-Labs/graphify （README 含架构、基准测试、隐私说明）。
- 工作原理：`docs/how-it-works.md`（三遍流程：代码 AST → 音视频转写 → 文档语义抽取；Leiden 社区检测；置信度评分；SHA256 缓存）。
