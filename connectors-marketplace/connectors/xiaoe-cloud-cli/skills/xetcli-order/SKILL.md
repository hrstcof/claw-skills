---
name: xetcli-order
version: "1.0.0"
description: "小鹅通订单业务 Skill：围绕订单列表查询、订单详情、买家识别、待付款订单识别和促单跟进清单组织只读业务场景；具体 CLI 参数和调用结构通过项目内 CLI 的 schema 命令按 Ref 动态获取。"
author: "Xiaoetong"
---

# xetcli-order

小鹅通订单业务技能。这里描述订单查询意图、只读执行规则、状态翻译和促单跟进边界；具体命令参数、字段结构和请求体由 `xiaoe-cloud-cli schema <ref> --format json` 决定。

## 适用场景

- 查询订单列表
- 查看订单详情
- 识别某段时间内谁买了
- 识别待付款订单
- 生成促单跟进清单

## 核心业务对象

- **订单**：交易记录，使用 `order_id` 标识
- **买家**：下单用户，响应中常见字段包括 `buyer_info.nickname`、`buyer_info.phone_number`、`order_info.user_id`
- **商品**：订单内商品，响应中常见字段包括 `good_list`、`goods_list`、`order_info.goods_name`
- **支付状态**：订单是否未支付、支付成功或支付关闭
- **订单状态**：待付款、待成交、待发货、已发货、已完成、已关闭

## 业务场景

### 查询订单列表

用于用户要按下单时间、订单号、用户、订单状态筛选订单，或者要知道某段时间“谁买了”。

- 命令 Ref：`orders.order.list`
- 执行方式：只读
- 必填业务条件：下单开始时间 `created_time_start`、下单结束时间 `created_time_end`
- 时间范围约束：开始和结束时间差值不能超过 31 天
- 参考：[`references/commands.md#订单列表`](references/commands.md#订单列表)

如果用户问“谁买了某商品”，先用订单列表按时间范围查询，再根据响应中的 `good_list`、`goods_list` 或 `order_info.goods_name` 做本地筛选；如果商品名无法稳定匹配，应让用户补充更明确的商品名、订单号、用户 ID 或更窄时间范围。

### 查看订单详情

用于用户提供订单号后，查看买家、商品、价格、支付、售后、发票、第三方信息等订单细节。

- 命令 Ref：`orders.order.detail`
- 执行方式：只读
- 必填业务条件：订单 ID `order_id`
- 参考：[`references/commands.md#订单详情`](references/commands.md#订单详情)

### 识别待付款订单

用于用户问“谁没付款”“待支付订单”“未支付名单”等场景。

- 使用订单列表 Ref：`orders.order.list`
- 请求体带 `order_state: 0`
- 如果响应里同时存在 `order_info.pay_state`，优先确认其为 `0`
- `payment_info` 在未支付订单中可能不存在，这是正常现象，不要当作错误

### 促单跟进清单

当前技能只支持基于订单查询结果生成促单跟进清单，不负责自动发送消息、外呼、改价、退款或关闭订单。

跟进清单默认包含：

- 订单号
- 买家昵称、用户 ID、手机号（如响应返回且跟进需要）
- 商品名称
- 下单时间
- 订单状态、支付状态
- 应付/实付金额（展示为元）
- 建议跟进重点，例如“待付款”“高金额订单”“下单时间较久”

如果用户要求“发消息催付”“自动促单”“修改未支付订单价格”等动作，说明当前订单 Skill 只开放只读查询和跟进清单，不执行写操作或触达动作。

## 执行规则

- 执行命令前，先根据场景选定 `references/commands.md` 中声明的 Ref
- 用 `xiaoe-cloud-cli schema <ref> --format json` 获取最新参数结构
- 根据 schema 和用户输入补齐必填业务字段
- 订单列表必须有 `created_time_start` 和 `created_time_end`，且范围不超过 31 天
- 用户使用“今天、昨天、近 7 天”等相对时间时，转换为明确的起止时间后再查询
- 如果必填业务字段缺失且无法从用户语境推断，先问用户，不要自行猜测
- 所有订单场景使用 `--read-only`
- 不使用 `orders.order.change-price`、`orders.order.order-refund` 或物流发货等写操作 Ref
- 输出时展示业务字段，不默认展示完整 payload、内部字段、union_id、头像 URL 或调试信息
- 金额字段通常以“分”为单位，展示给用户时转换为“元”
- 分页查询时遵守 schema 限制，订单列表 `page_size` 不超过 100

## 枚举规则

订单领域所有枚举翻译都引用：[`references/enums.md`](references/enums.md)

不得在业务场景说明中重复定义同一枚举。

## 不支持的请求

如果用户请求不在本 Skill 的业务场景或 `references/commands.md` 声明的 Ref 中：

1. 说明当前技能不支持该操作
2. 不通过泛化 schema 搜索扩展能力
3. 不猜测命令或接口路径

## References

- [`references/commands.md`](references/commands.md)
- [`references/enums.md`](references/enums.md)
