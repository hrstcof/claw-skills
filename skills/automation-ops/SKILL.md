---
name: automation-ops
description: 自动化运维——管理 WorkBuddy 自动化任务（automations）：产物规范（task-config.json / Desktop/WorkBuddy产物 / Server酱微信推送）、状态检查（查 workbuddy.db 的 automation_runtime_state 表，含 self-improving 滞后特例）、故障处置（优先修复旧实例）、连接器治理（ENAMETOOLONG 根因与断连）、自动化增删改查（automation_update）。Use when 用户要排查自动化执行状态、修复推送/调度故障、新建或调整定时任务、诊断 spawn ENAMETOOLONG、或配置 Server酱微信推送。
---

# 自动化运维 (Automation Ops)

本技能封装用户在自动化任务长期运维中沉淀并验证的规约，覆盖产物管理、状态巡检、故障处置、连接器治理与任务增删改查。所有操作默认可逆、需用户确认的关键动作（断连连接器、删除自动化）须二次确认。

## 能力范围

一、产物规范。所有自动化遵循统一产物管理：产物统一存放 `C:\Users\hrstc\Desktop\WorkBuddy产物\` 下按任务名分子目录；每个自动化 cwd 目录放置 `task-config.json`，定义 `output_dir`、`output_file`、`notify`、`sendkey` 等字段；prompt 启动协议——所有自动化 prompt 开头加入"先读 task-config.json"指令，确保 spawn session 知道产物路径；文件名用 `YYYY-MM-DD` 占位，运行时替换为当天日期。

二、微信推送（Server酱）。SendKey 统一从 task-config.json 读取，API：`https://sctapi.ftqq.com/{sendkey}.send`。**硬约束——中文推送编码坑**：用 `curl` 提交中文正文会按 GBK 编码导致报错 `30001`；须改用 Python `urllib` 以 UTF-8 提交（`data=urllib.parse.urlencode({...}).encode('utf-8')`），可正常推送。该坑为跨项目通用规则，不可回退到 curl。

三、状态检查。判断自动化执行状态必须查数据库，不依赖 MEMORY.md 静态记录。查询 `~/.workbuddy/workbuddy.db` 的 `automation_runtime_state` 表（JOIN `automations`）：`last_error = None` → 执行成功；`last_error` 有值 → 执行失败，值为错误信息。**self-improving 专项**：其 `last_run_at` 会滞后（实际多次执行后该字段仍停留前次时间，不随新执行刷新），判断是否在运行须以 `running` 标志（运行中=1）+ 本次实际产物（daily log / 自动化 memory.md）为准，不可用 last_run_at 推断"今日未执行"；其余用户侧自动化 last_run_at 刷新正常。

四、故障处置模式。某自动化长期卡在 PAUSED/失败态时，优先尝试修复旧实例；仅当确认无法修复时，才新建一个干净的替代自动化沿用原意图。若"旧的 PAUSED 实例 + 新的 ACTIVE 实例"并存，判断故障范围须区分二者——旧 PAUSED 是历史遗留，不应再计为活跃故障，以新实例运行状态为准。

五、连接器治理（ENAMETOOLONG）。根因：过多连接器（MCP servers / connectors）导致 session spawn 命令行参数超过 Windows 限制，表现为 `spawn ENAMETOOLONG`、session 无法启动、影响所有自动化任务。解决方案：在连接器管理页面手动断连不必要连接器，减少 spawn 负载；最佳实践：仅保持常用连接器连接，不常使用的及时断连（实例：8+ 自动化同时触发 ENAMETOOLONG，断连部分连接器后恢复）。断连属外部动作，须用户确认。

六、自动化增删改查。用 `automation_update` 工具：mode 含 list/view/create/update/delete；scheduleType 为 `once`（一次性，需 scheduledAt ISO 时间）或 `recurring`（需 rrule，如 DAILY/WEEKLY/MONTHLY）；可选 validFrom/validUntil 限定活跃期；prompt 内嵌任务本身（不含调度/workspace 细节）；recurring 任务默认 GMT+8 执行。

## 使用方法（命令/参数）

- 状态巡检脚本（Python，直连 sqlite3）：
```python
import sqlite3
conn = sqlite3.connect(r'C:\Users\hrstc\.workbuddy\workbuddy.db')
cur.execute('''
SELECT ar.automation_id, a.name, ar.last_run_at, ar.last_error, ar.running
FROM automation_runtime_state ar
JOIN automations a ON a.id = ar.automation_id
ORDER BY ar.last_run_at DESC
''')
# last_error = None → 成功；有值 → 失败
```
- 微信推送（UTF-8）：
```python
import urllib.parse, urllib.request
data = urllib.parse.urlencode({'title': '标题', 'desp': '正文'}).encode('utf-8')
urllib.request.urlopen(f'https://sctapi.ftqq.com/{sendkey}.send', data=data, timeout=10)
```
- 新建/调整任务：`automation_update(mode='create', name=..., prompt=..., scheduleType='recurring', rrule='FREQ=DAILY;...', cwds=..., status='ACTIVE')`。
- 连接器断连：引导用户在连接器管理页面操作（非本技能直接执行），仅给出建议清单。

## 注意事项与边界

- 不可逆动作二次确认：断连连接器、删除自动化、物理删除备份均须用户明确确认，且删除前先备份。
- 不碰内置配置：连接器/插件配置在 `~/.workbuddy/` 由平台管理，本技能只做"建议断连"与状态查询，不直接改写其配置文件。
- self-improving 滞后：巡检其状态时以 running+产物为准，勿因 last_run_at 旧而误判"今日未执行"。
- ENAMETOOLONG 与 Internal error 区分：前者是无法启动（spawn 参数超限），后者是已启动被平台拒绝，处置路径不同。
- 回复时间戳：所有回复开头标 `YYYY-MM-DD HH:MM:SS`（GMT+8）时间戳，再展开正文（全局规约）。

## 依赖与环境

- Python 3（系统版 3.12.10 或受管 3.13.12）含标准库 sqlite3、urllib；Server酱 SendKey 来自 task-config.json。
- `automation_update` 工具用于任务生命周期；连接器状态由平台 UI 管理。
- 与 `skill-library-tidy` 无直接关系；与用户级自动化产物目录、资料库推送通知链路协作。
