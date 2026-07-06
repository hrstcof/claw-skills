# xiaoe-cloud-cli 订单命令参考

本文件只记录订单 Skill 开放的稳定业务命令 Ref。执行前用 `xiaoe-cloud-cli schema <ref> --format json` 获取最新参数结构；不要用 `schema list` 或泛化搜索扩展本 Skill 的能力范围。

事实源：

- 订单列表 API 文档：<https://api-doc.xiaoe-tech.com/api_list/order/get_order_list_1.0.2.html>
- 订单详情 API 文档：<https://api-doc.xiaoe-tech.com/api_list/order/get_order_details_2.html>
- 本地 CLI schema：`orders.order.list`、`orders.order.detail`

通用约定：

- 只读命令使用 `--read-only --format json`
- 默认只向用户展示业务字段，不展示 payload、内部字段和命令细节
- 枚举翻译引用 `skills/xetcli-order/references/enums.md`
- 金额字段通常以“分”为单位，展示时转换为“元”

## 订单列表

Ref: `orders.order.list`

Command:

```bash
xiaoe-cloud-cli orders order list --read-only --data '<json>' --format json
```

Schema:

```bash
xiaoe-cloud-cli schema orders.order.list --format json
```

Required business inputs:

- 下单开始时间：`created_time_start`
- 下单结束时间：`created_time_end`
- 开始和结束时间差值不能超过 31 天

Common filters:

- 订单号：`order_id`
- 用户 ID：`user_id`
- 订单状态：`order_state`
- 订单类型：`order_type`
- 支付时间：`pay_time_start`、`pay_time_end`
- 结算状态：`settle_status`
- 售后状态：`aftersale_show_state`
- 页码：`page`
- 每页条数：`page_size`，限制 100 以内

Use for:

- 查询一段时间内的订单
- 查询“谁买了”
- 查询“谁没付款”
- 生成促单跟进清单
- 按订单号或用户 ID 定位订单

Output:

- 总数、页码、每页条数
- 订单号
- 买家昵称、手机号、用户 ID
- 商品名称、规格、数量
- 下单时间、支付时间
- 订单状态、支付状态、售后状态、发货状态
- 应付金额、实付金额、优惠金额、退款金额
- 支付渠道、第三方交易单号（如响应存在且用户需要）

### 待付款 / 促单清单

请求体带 `order_state: 0` 查询待付款订单：

```json
{
  "created_time_start": "YYYY-MM-DD 00:00:00",
  "created_time_end": "YYYY-MM-DD 23:59:59",
  "order_state": 0,
  "page": 1,
  "page_size": 100
}
```

输出促单清单时优先展示：

- 买家昵称、用户 ID、手机号
- 订单号
- 商品名称
- 下单时间
- 待付金额
- 订单状态：待付款
- 支付状态：未支付（如响应包含 `pay_state: 0`）
- 跟进建议

不要代表用户发送促单消息；这里只生成可供人工跟进的清单和话术建议。

## 订单详情

Ref: `orders.order.detail`

Command:

```bash
xiaoe-cloud-cli orders order detail --read-only --data '<json>' --format json
```

Schema:

```bash
xiaoe-cloud-cli schema orders.order.detail --format json
```

Required business inputs:

- 订单 ID：`order_id`

Use for:

- 查看某一笔订单是谁买的
- 查看订单商品明细、支付信息、价格信息
- 核对订单状态、支付状态、售后状态
- 查询发票、收货、第三方信息等详情（如响应存在且用户需要）

Output:

- 订单号
- 买家信息
- 商品列表
- 订单状态、支付状态、售后状态
- 下单时间、支付时间、更新时间
- 价格信息：原价、优惠、改价、运费、实付、退款
- 支付信息：支付渠道、商户单号、第三方交易单号
- 其他业务信息：发票、收货、核销、分销、第三方信息（按用户问题选择展示）
