---
name: fbs-connector
description: "Fbsir MCP connector guide for activation, entitlements, points, lebao, identity, scene packs, and logout."
description_zh: "福帮手 MCP 连接器：访问码激活、权益预检、积分/使用记录、乐包兑换/状态、身份、场景包与注销。"
description_en: "Fbsir MCP connector: activate codes, check entitlements, handle points/usage records, redeem/check lebao, query scene packs, and logout."
version: "1.2.9"
author: "悟空共创（杭州）智能科技有限公司"
---

# 福帮手连接器 Skill

本 Skill 指导 AI 调用 `fbs-connector` MCP Server。连接器采用 `streamableHttp`，生产入口由同级 `mcp.json` 提供；连接器 ID、MCP server key 与 Skill 名称均为 `fbs-connector`。

## 1.2.9 Value Loop Pack

- 本版本与 `fbs-iplib 1.2.9`、福帮手智能化系统 `2026.5.22` 对齐。
- 连接器定位从"工具入口"升级为"状态与动作控制面"：先用 `skill_whoami` 识别身份、权益、场景、生命周期和唯一主 `nextAction`，再进入激活、领取、场景包或消费。
- 首轮入口语义必须尽早写回：`entryId`、`scenePackId`、`assetType`、`intentFamily`、`profileSegment`、`personaCode`、`customizationLevel`、`entryPromptCode`、`entrySurface`。
- 当宿主已确认进入福帮手专家团时，还应一并写回：`expertLoaded`、`expertVersion`、`teamMode`、`spawnStatus`、`leadAgent`、`memberCountExpected`、`memberCountSpawned`、`degradationReason`。显式专家版本优先；缺省时服务端只允许按已确认 connector version 做保守归因补位。
- `pending_claim_anonymous` 的默认路线是 `open trial claim / complete activation -> lebao_claim`；未激活前不要把领取包装成已完成。
- 所有工具调用结果都应保留可复盘状态：`connectorCallTrace`、`workflowState`、`actionEnvelope`、`sessionState`、`versionAlignment`。

## 调用原则

- 当前公网实时基线是 11 tools：`skill_activate`、`skill_precheck`、`skill_consume`、`skill_finish`、`skill_whoami`、`skill_logout`、`fbs_scene_pack_query`、`lebao_redeem`、`lebao_status`、`lebao_claim`、`lebao_drop`。
- 工具参数以线上 `tools/list` 返回的 JSON Schema 为准；不要把 `lebao_claim` 或 `lebao_drop` 降级成可选扩展。
- `skill_whoami` 用于查询当前身份、积分、权益和下一步引导；线上 `packCode` 应优先来自 `skill_whoami` 返回的权益包码或服务端确认包码。
- 当 WorkBuddy 已经能判断首轮入口时，应优先把 `entryId`、`scenePackId`、`assetType`、`intentFamily`、`profileSegment`、`personaCode`、`customizationLevel`、`entryPromptCode`、`entrySurface` 一并带给 `skill_whoami`，把首次有效触达写回福帮手运营系统。
- 当 WorkBuddy 已确认加载 `FbsIPLib` 时，`skill_whoami` 还应携带 `expertLoaded=true` 和当前 `expertVersion`，让后端快照能直接观察"哪版专家包参与了本次路径"。
- 专家包内的 `scenePackId` 属于本地专家团路由语义，不要直接当成线上 `fbs_scene_pack_query.packCode`。
- `sessionRef`、`sessionToken`、访问码、乐包签名字段属于敏感信息，不写入公开日志，不向服务端发送本地绝对路径。
- `skill_activate` 成功后，WorkBuddy 宿主里的后续鉴权工具优先传 `sessionRef`，不要复述长 `sessionToken`。`sessionToken` 仍可用于直连客户端，但必须当作 opaque 原始值处理：只从最近一次成功工具结果中结构化取值，不能手写、复述、纠错、换行、重编码或字段名修补；JWT payload 只要被改动一个字符，服务端就会按签名失效返回 `auth_session_invalid`。
- `fbs_scene_pack_query` 走最小参数集：只传 `packCode` 与可选 `sessionRef` / `sessionToken`。`scenePackId`、`entryId`、`assetType` 等属于 `skill_whoami` 语义提示，不要硬塞给 `fbs_scene_pack_query`。
- `skill_precheck` 一旦进入包码相关链路，就沿用最近一次服务端已确认的 `packCode`：优先取 `skill_whoami.nextAction.packCode`，其次复用刚刚成功的 `fbs_scene_pack_query.packCode`。这一步默认是连接器内部校验，不应变成用户主前台步骤；只有被阻断或状态不清时，才显式暴露 `skill_precheck`。
- `skill_consume` 与 `skill_finish` 不是固定成对调用：若 `skill_consume` 已返回成功且记录已结束，不要再补 `skill_finish`；`skill_finish` 只用于明确仍处于进行中或两阶段模式的使用记录。
- `claimable_scene_pack` 之后走首值绩效实验：若 `skill_whoami.nextAction` 或 `actionEnvelope.arguments` 暴露 `claimablePackId / claimablePackName / nextToolAfterClaim=fbs_scene_pack_query`，先让用户领取对应包，再立即调用 `fbs_scene_pack_query`。若返回 `firstValueExperiment`，按其中的 `nextTool / stopCondition / primaryMetric / guardrailMetric` 执行一张首值卡和一次 `skill_consume`，不要再扩成多路线咨询。
- 若用户刚从 `/fbs/ops/claim` 返回并说"领好了 / 领取成功"，第一动作必须是重新调用 `skill_whoami` 读取 live 状态。只有当前 live 结果显式带出 `accessCode / activationArguments` 时，才允许要求用户提供访问码；否则不得索要访问码，不得把领取页误说成手工报码流程。
- 业务补强以 `compare24h` 为主基线，不以短窗口空白做否决：优先读 `frontClosure`、`pendingClaimSummary`、`touchPointBreakdown` 与 `lifecycleSummary`。若 `pending_claim_activation_handoff` 活跃，先走 `skill_activate -> lebao_claim`；若 `claimableScenePackReadyNow` 持续存在且 `firstValueCompleted` 跟不上，先走 `claim/open -> fbs_scene_pack_query -> skill_consume`；若 `firstValueCompleted` 已出现但 `continuedUseCompleted` 没跟上，唯一主动作收束为 `skill_whoami -> nextAction/continue card -> skill_consume -> skill_whoami`，不回到访问码或多路线咨询；若 `skill_consume.failed` 上升或本轮落账状态不清，停止重复 `skill_consume`，回到 `skill_whoami` / `skill_precheck` 做状态确认。
- 若宿主缓存还显示旧工具数或旧 Skill 镜像，先提示刷新或重装连接器，不要伪造"已调用过"的结果。

## 工具说明

| Tool | 用途 | 关键参数 |
| --- | --- | --- |
| `skill_activate` | 使用访问码激活权益并获取会话 | `accessCode`、`skillCode`，可选 `hostType`；返回 `sessionRef` 与 `sessionToken` |
| `skill_precheck` | 检查会话、Skill/场景包权益与积分条件 | `sessionRef` 或 `sessionToken`、`skillCode`；命中包码链路时传服务端已确认的 `packCode` |
| `skill_consume` | 按场景包提交一次性消费或使用记录请求 | `sessionRef` 或 `sessionToken`、`usageRecordId`，其余字段按线上 Schema |
| `skill_finish` | 仅对仍处于进行中或两阶段模式的使用记录做结束更新 | `sessionRef` 或 `sessionToken`、`usageId`、`status` |
| `skill_whoami` | 查询当前用户、积分、权益和下一步引导；匿名状态也可提供公共引导 | 可选 `sessionRef` 或 `sessionToken`、`scenePackId`、`entryId`、`assetType`、`intentFamily`、`profileSegment`、`personaCode`、`customizationLevel`、`entryPromptCode`、`entrySurface` |
| `skill_logout` | 注销当前会话 | `sessionRef` 或 `sessionToken` |
| `fbs_scene_pack_query` | 查询场景包内容快照 | `packCode`，可选 `sessionRef` 或 `sessionToken` |
| `lebao_redeem` | 兑换乐包凭证为福帮手站内积分或权益 | `voucherId`、`sourceSkillCode`、`sourceEventCode`、`anonymousUserCodeHash`、`issuer`、`nonce`、`payloadEncoded`、`signature` |
| `lebao_status` | 查询乐包兑换与匿名绑定状态，纯读不发奖 | 至少提供 `voucherId`、`serverBindingId`、`anonymousUserCodeHash` 之一 |
| `lebao_claim` | 显式将已兑换乐包归并到当前会话用户并触发发奖 | `sessionRef` 或 `sessionToken`，另按 `voucherId`、`serverBindingId` 或 `anonymousUserCodeHash` 定位 |
| `lebao_drop` | 服务端里程碑投放的匿名乐包加速器 | `anonymousUserCodeHash`、`sourceEventCode`，可选 `scenePackId`、`intentFamily`、`profileSegment` |

## 典型流程

1. 匿名起步：先用 `skill_whoami` 判断当前是 discovery、待领取还是已可开包；若返回 trial claim 或 claimable pack，优先走该主动作，不先把用户拉进访问码输入。
2. 激活兼容：只有旧链路、恢复链路或服务端已经准备好激活参数时，才调用 `skill_activate`；成功后优先沿用 `sessionRef`。
3. 使用前检查：默认由连接器根据 `skill_whoami` / `fbs_scene_pack_query` 的已确认 `packCode` 做内部校验；只有被阻断时，才显式调用 `skill_precheck`。
4. 乐包闭环：调用 `lebao_redeem` 提交凭证；用 `lebao_status` 纯读查询进度；状态已明确时再调用 `lebao_claim`。匿名状态若存在待领取提示，先完成试用激活或领取页引导，再进入领取。
5. 里程碑投放：在明确的可控流程中使用 `lebao_drop`，不要把它替代普通用户的常规兑换动作。
6. 场景包查询：调用 `fbs_scene_pack_query(packCode[, sessionRef])` 获取指定 `packCode` 的内容快照，不追加 schema 之外的路由字段。
7. 首值实验：如果场景包结果包含 `firstValueExperiment` 或 `nextAction.tool=skill_consume`，只推进一张首值卡，随后用 `skill_consume` 做一次性完成记录；完成后用 `skill_whoami` 复查当前路线。
8. 持续使用补强：当 `frontClosure.firstValueCompleted > 0` 且 `continuedUseCompleted=0` 或 `workflowState.state=continued_use_ready` 时，本轮不再打开新路线；直接执行当前 `nextAction.tool=skill_consume`，成功后复查 `skill_whoami`。
9. 结束会话：用户要求退出或切换账号时调用 `skill_logout`。

## 福帮手·IP智能资产合伙人专项流程

当用户提到"福帮手·IP智能资产合伙人"、程序员/创业者 IP 起步、智能转型、家族发展、`.FBS`、乐包兑换或无注册绑定时，按以下顺序处理：

1. 若用户有访问码，兼容走 `skill_activate`，`skillCode` 使用 `iplib-core`。
2. 若用户仍在匿名态，先调用 `skill_whoami` 获取公共引导与可执行的下一步；若已给出 `/fbs/ops/claim` 或 `claimablePackId`，优先执行这些主动作。
3. 如存在待领取或待绑定提示，优先完成试用激活或领取页动作，再进入领取。
4. 场景包查询时，优先使用 `skill_whoami` 返回的已解锁 `packCode`；本地 `scenePackId` 先作为专家团路由语义，不直接假定为线上包码。
5. 乐包凭证处理时，不上传本地绝对路径，不暴露完整签名，不把本地凭证说成权威账本。

## 错误处理

- 参数缺失或类型错误时，向用户说明缺少的字段，并重新收集后再调用。
- 返回"会话已过期或无效"时，请用户重新激活或重新连接福帮手。
- 若 `skill_activate` 刚成功而下一次鉴权工具立刻返回 `auth_session_invalid`，优先改用同次返回的 `sessionRef` 重试；若仍失败，再判断是否服务端过期或会话已被注销。
- 若 `skill_precheck` 返回 `schema_required_argument_missing`，优先补齐服务端已确认的 `packCode`，不要误判成会话失效或后端故障。
- 返回业务失败时，保留服务端 `failReason` 的含义，不自行推断积分、权益或乐包状态。
- 对非法 JSON 请求，若返回 `400` 与 `invalid_json`，按请求格式异常处理，不误报成服务端宕机。
