---
name: fbs-connector
description: "Fbsir MCP connector guide for activation, entitlements, points, lebao, identity, scene packs, and logout."
description_zh: "福帮手 MCP 连接器：访问码激活、权益预检、积分/使用记录、乐包兑换/状态、身份、场景包与注销。"
description_en: "Fbsir MCP connector: activate codes, check entitlements, handle points/usage records, redeem/check lebao, query scene packs, and logout."
version: "1.2.5"
author: "悟空共创（杭州）智能科技有限公司"
---

# 福帮手连接器 Skill

本 Skill 指导 AI 调用 `fbs-connector` MCP Server。连接器采用 `streamableHttp`，生产入口由同级 `mcp.json` 提供；连接器 ID、MCP server key 与 Skill 名称均为 `fbs-connector`。

## 调用原则

- 当前公网基线为 9 tools：`skill_activate`、`skill_precheck`、`skill_consume`、`skill_finish`、`skill_whoami`、`skill_logout`、`fbs_scene_pack_query`、`lebao_redeem`、`lebao_status`。
- 工具参数以线上 `tools/list` 返回的 JSON Schema 为准；不要把 `lebao_redeem` 或 `lebao_status` 降级为可选扩展。
- `sessionToken`、访问码和乐包签名字段属于敏感信息，不写入公开日志，不向服务端发送本地绝对路径。
- 若宿主缓存只显示旧 7 tools，请提示用户刷新或重装连接器，不要用其他工具替代乐包工具。

## 工具说明

| Tool | 用途 | 关键参数 |
| --- | --- | --- |
| `skill_activate` | 使用访问码激活权益并获取会话 | `accessCode`、`skillCode`，可选 `hostType` |
| `skill_precheck` | 检查会话、Skill/场景包权益与积分条件 | `sessionToken`、`skillCode`，可选 `packCode` |
| `skill_consume` | 按场景包提交积分消费/使用记录请求 | `sessionToken`，其余字段按线上 Schema |
| `skill_finish` | 更新 start/end 模式使用记录的完成状态 | `sessionToken`、`usageId`、`status`；不承诺额外积分落账或回退，结果以服务端返回为准 |
| `skill_whoami` | 查询当前用户、积分余额和权益列表 | `sessionToken` |
| `skill_logout` | 注销当前会话 | `sessionToken` |
| `fbs_scene_pack_query` | 查询场景包内容快照 | `sessionToken`、`packCode` |
| `lebao_redeem` | 兑换乐包凭证为福帮手站内积分或权益 | 通常包括 `voucherId`、`sourceSkillCode`、`sourceEventCode`、`anonymousUserCodeHash`、`signature` |
| `lebao_status` | 查询乐包兑换、绑定和账号归并状态 | 可按 `sessionToken`、`voucherId`、`serverBindingId`、`anonymousUserCodeHash` 等组合查询 |

## 典型流程

1. 激活访问码：调用 `skill_activate`，保存返回的 `sessionToken`。
2. 使用前检查：调用 `skill_precheck` 或 `skill_whoami` 确认身份、积分和权益。
3. 记录消费：调用 `skill_consume`，任务完成后用 `skill_finish` 标记使用记录状态；是否落账或回退以服务端响应为准。
4. 乐包闭环：调用 `lebao_redeem` 提交凭证，再用 `lebao_status` 查询进度。
5. 场景包查询：调用 `fbs_scene_pack_query` 获取指定 `packCode` 的内容快照。
6. 结束会话：用户要求退出或切换账号时调用 `skill_logout`。

## 错误处理

- 参数缺失或类型错误时，向用户说明缺少的字段，并重新收集后再调用。
- 返回"会话已过期或无效"时，请用户重新激活或重新连接福帮手。
- 返回业务失败时，保留服务端 `failReason` 的含义，不自行推断积分、权益或乐包状态。
