# MEMORY.md - 跨项目长期记忆

## 用户偏好与指令

### 数据引用规范（2026-05-27，2026-06-04 强化）
回答中涉及数据和比较时，引用需穿透网络百科，追溯至权威原始来源（如专业智库、官方统计、行业研究报告等），无法确证来源的内容不予引用。

**绝对红线（2026-06-04）**：所有数据、事实必须具有可追溯的明确来源，**禁止任何形式的推断、推测、估算或基于行业常识的比例拆分**。无来源 = 不使用。有来源但不能确认具体数值的 = 仅引用可确认部分。此规则为硬性约束，不可破例。

---

### 浏览器自动化规范（2026-05-29）
所有浏览器自动化任务，优先使用 LightPanda 方案：
1. 先检测 LightPanda 是否已在 WSL2 中运行（CDP 端点 `ws://<WSL_IP>:9222/` 是否可连通）
2. 若未运行，提示用户手动运行 `lightpanda.bat`（路径：`C:\Users\hrstc\lightpanda.bat`）
3. LightPanda 方案执行失败后，再考虑 agent-browser / playwright-cli 等其他方案
4. LightPanda CDP 端点通过运行 `lightpanda.bat` 输出的 `WSL IP` 获取，格式为 `ws://<WSL_IP>:9222/`

---

### 在职单位信息（2026-06-02）
- **在职公司全称**：南京龙电华鑫新能源材料产业技术研究院有限公司
- **所属集团**：深圳龙电华鑫控股集团股份有限公司
- **公司性质**：新能源材料产业技术研究院（集应用研究、技术创新、成果转化、产业孵化于一体）
- **核心领域**：高性能电解铜箔（锂电铜箔、电子电路铜箔等新能源关键材料）
- **所在地**：南京市溧水经济开发区新能源大道98号
- **关联实体**：南京龙鑫电子科技有限公司（集团华东制造总部，年产值约40亿）

---

### 自动化任务产物规范（2026-06-03）
所有自动化任务遵循统一产物管理规范：
1. **产物统一存放**：`C:\Users\hrstc\Desktop\WorkBuddy产物\` 下按任务名分子目录
2. **配置文件**：每个自动化 cwd 目录下放置 `task-config.json`，定义 `output_dir`、`output_file`、`notify`、`sendkey` 等字段
3. **prompt 启动协议**：所有自动化 prompt 开头加入"先读 task-config.json"指令，确保 spawn session 知道产物路径
4. **微信推送**：Server酱 SendKey 统一从 task-config.json 读取，API: `https://sctapi.ftqq.com/{sendkey}.send`
5. **日期格式**：文件名中用 `YYYY-MM-DD` 占位，运行时替换为当天日期

---

### 连接器管理规范（2026-06-04）
**ENAMETOOLONG 故障根因**：过多连接器导致 session spawn 命令行参数超过 Windows 限制。
- 启用过多连接器（MCP servers / connectors）会显著增加 spawn 时的环境变量和命令行参数长度
- ENAMETOOLONG 表现为 session 无法启动（`spawn ENAMETOOLONG`），影响所有自动化任务
- **解决方案**：在连接器管理页面手动断连不必要连接器，减少 spawn 负载
- **最佳实践**：仅保持常用连接器连接状态，不常使用的及时断连
- **06-03 实例**：8+ 个自动化同时触发 ENAMETOOLONG，用户断连部分连接器后恢复正常

---

### 回复时间戳规范（2026-06-15）
**所有回复必须在开头标明时间戳**，格式为 `YYYY-MM-DD HH:MM:SS`（GMT+8 北京时间），然后再展开正文内容。
- 适用于所有场景下的每一次回复，不可遗漏
- 时间戳单独占一行，格式示例：`2026-06-15 15:01:29`
- 时间戳之后空一行再写正文

---

### 自动化状态检查规范（2026-06-18）

**重要教训**：判断自动化执行状态必须查数据库，不能依赖 MEMORY.md 静态记录。

- MEMORY.md 中的"各自动化实际运行状态"是静态记录，会过时
- 正确的做法：直接查询 `~/.workbuddy/workbuddy.db` 数据库中的 `automation_runtime_state` 表
- 查询代码：

```python
import sqlite3
conn = sqlite3.connect(r'C:\Users\hrstc\.workbuddy\workbuddy.db')
cur.execute('''
SELECT ar.automation_id, a.name, ar.last_run_at, ar.last_error, ar.running
FROM automation_runtime_state ar
JOIN automations a ON a.id = ar.automation_id
ORDER BY ar.last_run_at DESC
''')
# last_error = None → 执行成功
# last_error 有值 → 执行失败，值为错误信息
```

- **适用场景**：检查自动化执行状态、排查自动化故障、self-improving 任务中核实自动化状态

---

### 自动化 Internal Error 故障排查（2026-06-22）

- 06-22 经典电影推荐自动化执行失败
- 错误信息：`Automation prompt stopped before completion: refusal: {"code":-32603,"message":"Internal error"}`
- **特征**：自动化任务在执行过程中被平台拒绝，非用户侧代码错误
- **可能原因**：平台内部瞬时错误、模型 API 临时故障、自动化 prompt 触发内容审查
- **处理建议**：观察下次调度是否自动恢复；若持续失败，检查自动化 prompt 是否包含敏感词或格式错误
- **与 ENAMETOOLONG 的区别**：Internal error 是任务已启动但被平台拒绝，ENAMETOOLONG 是任务无法启动
- **06-23 验证**：经典电影推荐自动化已自动恢复成功，证实 Internal error 多为瞬时故障，优先观察而非立即干预

---

### conversation_search 索引延迟规律（2026-07-02）

**核心规律**：conversation_search 索引延迟约 **1 天**。

- 当天会话（尤其是当天 17:30 之后）**不可检索**
- 昨天及更早的会话**正常命中**
- **对 self-improving 的影响**：每日 16:30 执行时，只能捕获**昨天及以前**的会话内容
- **应对策略**：若需要分析今天的工作，需等待明日 self-improving 执行时补录
- **搜索无结果时的判断**：应先标注"搜索未命中"，而非直接下结论"无新工作"
- **适用场景**：所有依赖 conversation_search 获取历史上下文的任务（self-improving、周回顾、月度总结等）

---
location_authorized: true
