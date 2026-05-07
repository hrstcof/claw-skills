---
name: fbs-connector
description: "福帮手项目生态连接器。连接访问码激活、权益预检、乐包积分、身份与场景包查询。"
description_zh: "福帮手项目生态连接器。连接访问码激活、权益预检、乐包积分、身份与场景包查询。"
description_en: "Fubangshou connector for activation, entitlement checks, points, identity and scene-pack queries."
version: 1.0.0
allowed-tools: Read,Write,Bash
---

# 福帮手连接器

该 Skill 调用 `fbs-connector` MCP Server 暴露的 7 个工具。连接器标识、英文发布名与 MCP server key 统一为 `fbs-connector`；用户侧正式命名统一为"福帮手"。

## 设计原则

- 连接器属于宿主接入基础设施，不与任何单一专家包耦合。
- 专家团与技能包可复用同一连接器能力。
- 连接器标识统一为 `fbs-connector`，不再使用 `fbs-skill` / `fbs-connector` 分层。
- 连接器不应绑死某个技能包版本。

## 触发场景

当用户提到以下关键词时，自动加载此 Skill：
- "激活"、"访问码"、"激活码"、"FBS-"
- "积分"、"积分余额"、"权益"、"权益列表"
- "场景包"、"pack"
- "消费"、"消耗积分"、"扣积分"
- "注销会话"、"退出福帮手"、"退出FBS"

## Tools 说明

### 1. skill_activate — 激活访问码
**用途**: 通过访问码激活 Skill 权益，返回 session_token
**参数**:
- `accessCode` (必填): 访问码，格式 FBS-XXXX-XXXX-XXXX
- `skillCode` (必填): Skill 编码，如 iplib-core、fbs-bookwriter
- `hostType` (可选): WORKBUDDY 或 DEVBUDDY，默认 WORKBUDDY
**返回**: sessionToken, userId, pointsBalance 等

### 2. skill_precheck — 权益预检
**用途**: 校验当前用户是否有指定场景包权益和足够积分
**参数**:
- `sessionToken` (必填): JWT 会话令牌
- `skillCode` (必填): Skill 编码
- `packCode` (可选): 场景包编码，如 iplib-successor-pro
**返回**: 权益状态、积分余额、过期时间

### 3. skill_consume — 乐包积分消费（第一阶段）
**用途**: 按场景包消费积分（两阶段消费第一阶段）
**参数**:
- `sessionToken` (必填): JWT 会话令牌
- `packCode` (可选): 场景包编码
- `skillCode` (可选): Skill 编码
- `usageRecordId` (可选): 幂等业务流水号
**返回**: usageId（用于第二阶段 skill_finish 确认落账）

### 4. skill_finish — 确认/回退消费（第二阶段）
**用途**: 确认消费落账或回退积分
**参数**:
- `sessionToken` (必填): JWT 会话令牌
- `usageId` (必填): skill_consume 返回的 usageId
- `status` (必填): 1=确认落账, 2=回退积分
**返回**: 操作结果

### 5. skill_whoami — 查看当前身份
**用途**: 查看当前会话的用户身份、积分余额和权益列表
**参数**:
- `sessionToken` (必填): JWT 会话令牌
**返回**: userId, pointsBalance, entitlements 等

### 6. skill_logout — 注销会话
**用途**: 主动注销当前会话，将 token 加入黑名单
**参数**:
- `sessionToken` (必填): JWT 会话令牌
**返回**: 注销确认

### 7. fbs_scene_pack_query — 查询场景包
**用途**: 查询 FBS 后台中的场景包内容快照
**参数**:
- `sessionToken` (必填): JWT 会话令牌
- `packCode` (必填): 场景包编码
**返回**: 场景包完整内容快照

## 工作流程

### 标准流程：激活 → 使用 → 退出
1. 用户提供访问码 → 调用 `skill_activate` → 获取 sessionToken
2. 后续操作传入 sessionToken → 调用 `skill_whoami` / `skill_precheck` / `fbs_scene_pack_query`
3. 使用完毕 → 调用 `skill_logout` 注销

### 消费流程：两阶段确认
1. 调用 `skill_precheck` 校验权益
2. 调用 `skill_consume` 预扣积分 → 获取 usageId
3. 调用 `skill_finish` (status=1) 确认落账 或 (status=2) 回退

## 注意事项

- sessionToken 由 `skill_activate` 返回，有效期 15 分钟，会自动续期
- 乐包积分消费是两阶段模式：先 consume 预扣，再 finish 确认
- 访问码不区分大小写，格式为 FBS-XXXX-XXXX-XXXX
- 如果 sessionToken 过期，需重新 activate
