# 记录操作

## 1. dbsheet.create_records

#### 功能说明

在指定数据表中批量创建记录，通过字段名称或字段 ID 指定各字段的值。



#### 操作约束

- **后置验证**：list_records 确认记录已创建

#### 调用示例

批量创建记录：

```json
{
  "file_id": "string",
  "sheet_id": 3,
  "records": [
    {
      "fields": {
        "名称": "任务A",
        "数量": 10,
        "状态": "待处理"
      }
    },
    {
      "fields": {
        "名称": "任务B",
        "数量": 20
      }
    }
  ]
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 目标数据表 ID
- `records` (array, 必填): 要创建的记录列表，每项包含 `fields` 对象（字段名→值映射）
- `prefer_id` (boolean, 可选): 是否使用字段 ID 作为 key，默认 `false`（使用字段名）
- `value_prefer_id` (boolean, 可选): 字段值是否使用 ID 表示
- `omit_failure` (boolean, 可选): 部分记录创建失败时是否继续；默认值：`false`
- `text_value` (string, 可选): 文本值格式：`"original"`（原始值）或 `"display"`（显示值）
- `link_value` (string, 可选): 关联字段值格式：`"id"` 或 `"value"`
- `add_select_item` (boolean, 可选): 是否自动新增不存在的选项；默认值：`true`

#### 返回值说明

```json
{
  "detail": {
    "records": [
      { "id": "T", "fields": { "名称": "任务A", "数量": 10, "状态": "待处理" } },
      { "id": "U", "fields": { "名称": "任务B", "数量": 20 } }
    ]
  },
  "result": "ok"
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `detail.records[].id` | string | 新建记录 ID |
| `detail.records[].fields` | object | 各字段的值 |
| `result` | string | ok 表示成功 |


---

## 2. dbsheet.update_records

#### 功能说明

批量更新数据表中已有记录的字段值，每条记录必须提供记录 ID。


#### 操作约束

- **前置检查**：get_record 或 list_records 确认目标记录存在及当前值
- **后置验证**：get_record 确认更新结果

#### 调用示例

批量更新记录：

```json
{
  "file_id": "string",
  "sheet_id": 3,
  "records": [
    {
      "id": "B",
      "fields": {
        "名称": "更新后的名称",
        "状态": "已完成"
      }
    },
    {
      "id": "C",
      "fields": {
        "数量": 999
      }
    }
  ]
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 目标数据表 ID
- `records` (array, 必填): 要更新的记录列表，每项必须包含 `id`（记录 ID）和 `fields`（字段值映射）
- `prefer_id` (boolean, 可选): 是否使用字段 ID 作为 key
- `value_prefer_id` (boolean, 可选): 字段值是否使用 ID 表示
- `omit_failure` (boolean, 可选): 部分记录更新失败时是否继续；默认值：`false`
- `text_value` (string, 可选): 文本值格式：`"original"`（原始值）或 `"display"`（显示值）
- `link_value` (string, 可选): 关联字段值格式：`"id"` 或 `"value"`
- `add_select_item` (boolean, 可选): 是否自动新增不存在的选项

#### 返回值说明

```json
{
  "detail": {
    "records": [
      { "id": "B", "fields": { "名称": "更新后的名称", "状态": "已完成" } },
      { "id": "C", "fields": { "数量": 999 } }
    ]
  },
  "result": "ok"
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `detail.records` | array | 更新后的记录列表，每项包含 `id` 和 `fields` |
| `result` | string | ok 表示成功 |


---

## 3. dbsheet.list_records

#### 功能说明

分页遍历数据表中的记录，支持按视图过滤、指定返回字段，以及通过 `filter` 参数实现复杂查询条件（多字段 AND/OR 组合筛选）。



#### 调用示例

基础分页查询：

```json
{
  "file_id": "string",
  "sheet_id": 1,
  "page_size": 100,
  "offset": "",
  "fields": [
    "名称",
    "状态",
    "截止日期"
  ]
}
```

带筛选条件查询：

```json
{
  "file_id": "string",
  "sheet_id": 1,
  "page_size": 100,
  "offset": "",
  "filter": {
    "mode": "AND",
    "criteria": [
      {
        "field": "状态",
        "op": "Intersected",
        "values": [
          "进行中"
        ]
      },
      {
        "field": "数量",
        "op": "Greater",
        "values": [
          "10"
        ]
      },
      {
        "field": "名称",
        "op": "Contains",
        "values": [
          "关键词"
        ]
      }
    ]
  }
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 目标数据表 ID
- `page_size` (integer, 可选): 每页记录数
- `offset` (string, 可选): 翻页游标，首次请求传空字符串，后续传响应中的 `offset` 值
- `view_id` (string, 可选): 按指定视图返回记录
- `max_records` (integer, 可选): 最多返回的记录总数
- `fields` (array, 可选): 只返回指定字段列表，不填则返回所有字段
- `filter` (object, 可选): 筛选条件
  - `mode` (string, 必填): 条件连接方式：`"AND"` 或 `"OR"`
  - `criteria` (array, 必填): 筛选条件列表
    - `field` (string, 必填): 字段名称或 ID
    - `op` (string, 必填): 筛选操作符（见附录：筛选规则）
    - `values` (array, 可选): 筛选值，`Empty`/`NotEmpty` 时可省略
- `prefer_id` (boolean, 可选): 是否使用字段 ID 作为 key
- `text_value` (string, 可选): 文本值格式：`"original"`（原始值）或 `"display"`（显示值）
- `link_value` (string, 可选): 关联字段值格式：`"id"` 或 `"value"`
- `show_record_extra_info` (boolean, 可选): 是否返回记录额外信息
- `show_fields_info` (boolean, 可选): 是否在响应中返回字段定义信息

> **分页说明**：响应中的 `offset` 指向下一页第一条记录，下次请求将该值传入 `offset` 即可翻页。最后一页不再返回 `offset`。


#### 返回值说明

```json
{
  "detail": {
    "offset": "D",
    "records": [
      { "id": "E", "fields": { "名称": "任务A", "状态": "进行中", "数量": 15 } },
      { "id": "F", "fields": { "名称": "任务B", "状态": "进行中", "数量": 20 } }
    ]
  },
  "result": "ok"
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `detail.offset` | string | 下一页游标，无更多数据时不返回此字段 |
| `detail.records[].id` | string | 记录 ID |
| `detail.records[].fields` | object | 各字段的值 |
| `result` | string | ok 表示成功 |


---

## 4. dbsheet.get_record

#### 功能说明

获取数据表中某条指定记录的完整字段内容。


#### 调用示例

获取单条记录：

```json
{
  "file_id": "string",
  "sheet_id": 3,
  "record_id": "B"
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 目标数据表 ID
- `record_id` (string, 必填): 记录 ID
- `prefer_id` (boolean, 可选): 是否使用字段 ID 作为 key
- `text_value` (string, 可选): 文本值格式：`"original"`（原始值）或 `"display"`（显示值）
- `link_value` (string, 可选): 关联字段值格式：`"id"` 或 `"value"`
- `show_record_extra_info` (boolean, 可选): 是否返回记录额外信息
- `show_fields_info` (boolean, 可选): 是否返回字段定义信息

#### 返回值说明

```json
{
  "detail": {
    "id": "B",
    "fields": {
      "名称": "任务A",
      "数量": 123,
      "日期": "2021/5/1",
      "状态": "未开始"
    }
  },
  "result": "ok"
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `detail.id` | string | 记录 ID |
| `detail.fields` | object | 各字段的值 |
| `result` | string | ok 表示成功 |


---

## 5. dbsheet.delete_records

#### 功能说明

批量删除数据表中的指定记录。


#### 操作约束

- **前置检查**：list_records 或 get_record 核对拟删记录内容
- **用户确认**：批量删除记录不可恢复，必须向用户确认记录列表和数量
- **禁止**：未经用户在对话中明确同意，禁止调用

#### 调用示例

批量删除记录：

```json
{
  "file_id": "string",
  "sheet_id": 3,
  "records": [
    {
      "id": "B"
    },
    {
      "id": "C"
    }
  ]
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 目标数据表 ID
- `records` (array, 必填): 要删除的记录列表，每项包含 `id`
- `mode` (string, 可选): 删除模式，`"include"` 表示删除指定记录
- `is_batch` (boolean, 可选): 是否批量操作模式

#### 返回值说明

```json
{
  "detail": {
    "records": [
      { "id": "B", "deleted": true },
      { "id": "C", "deleted": true }
    ]
  },
  "result": "ok"
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `detail.records` | array | 删除结果列表，每项包含 `id` 和 `deleted` |
| `result` | string | ok 表示成功 |


---

## 6. dbsheet.records_list

#### 功能说明

对应开放平台「列举记录 list-record」能力：请求为 JSON 体（application/json）。网关路径不含 /list-record 段，与 SkillHub 直链一致。

**请求体（均在 JSON 内，无 URL query）**：下列名为 Skill 侧 snake_case；SkillHub 发往网关时会转为开放平台 JSON 所用 camelCase（如 `prefer_id`→`preferId`、`page_size`→`pageSize`）。

| 名称 | 类型 | 必填 | 说明 |
|------|------|------|------|
| fields | array[string] | 是* | 指定返回记录中的字段；*文档写必填，若不填则默认返回全部字段。`prefer_id=true` 时填字段 id，否则填字段名 |
| filter | object | 否 | 筛选条件 |
| filter.criteria | array[object] | 条件内必填 | 条件数组，结构见多维表格参数说明 |
| max_records | integer | 否 | 最多取前 max_records 条；不填则不限 |
| page_size | integer | 否 | 每页大小，默认 100，范围 1–1000 |
| page_token | string | 否 | 分页游标；有下一页时用上次的 page_token |
| prefer_id | boolean | 否 | 为 true 时 fields 等按字段 id 解析 |
| show_fields_info | boolean | 否 | 是否额外返回字段元信息（类似 Schema fields） |
| show_record_extra_info | boolean | 否 | 是否返回创建者、创建时间、最后修改者、最后修改时间等 |
| text_value | string | 否 | 不填默认 original；可选 original、text、compound |
| view_id | string | 否 | 指定视图则从该视图取用户可见记录；不填从工作表取 |

SkillHub：未传 `body` 或仅 `{}` 时合并默认 `prefer_id=false`、`show_fields_info=false`、`text_value=original`；可与顶层同名字段或整包 `body` 混用，**同键以 MCP 顶层为准**。

**与 `dbsheet.list_records` 区别**：本接口走 Open 网关直链；`list_records` 走 core/execute。日常读数优先 `list_records`。


> filter.criteria 的结构需符合多维表格开放接口对筛选条件的约定。
> 若在网关侧直接使用 JSON，请使用 camelCase 顶层字段名；经 SkillHub 调用时可用本 Skill 的 snake_case 参数。

#### 调用示例

最简（依赖 SkillHub 默认体）：

```json
{
  "file_id": "string",
  "sheet_id": 1,
  "body": {}
}
```

分页与视图：

```json
{
  "file_id": "string",
  "sheet_id": 1,
  "view_id": "B",
  "page_size": 50,
  "page_token": ""
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 数据表 ID
- `body` (object, 可选): 可选整包请求体；与顶层字段混用时同键以顶层为准
- `fields` (array, 可选): 请求体 fields，不填则服务端返回全部列；prefer_id 决定用字段名或 id
- `filter` (object, 可选): 请求体 filter，内含 criteria 数组
- `max_records` (integer, 可选): 请求体 max_records
- `page_size` (integer, 可选): 请求体 page_size，默认 100，1–1000
- `page_token` (string, 可选): 请求体 page_token 分页游标
- `prefer_id` (boolean, 可选): 请求体 prefer_id
- `show_fields_info` (boolean, 可选): 请求体 show_fields_info
- `show_record_extra_info` (boolean, 可选): 请求体 show_record_extra_info
- `text_value` (string, 可选): 请求体 text_value：original / text / compound
- `view_id` (string, 可选): 请求体 view_id，按视图取数

所有列举参数均在 **POST JSON 请求体** 中，不拼 URL query。

**SkillHub 默认体**：`prefer_id=false`、`show_fields_info=false`、`text_value=original`。

若同时传 `body` 与顶层字段，同键以 **顶层** 为准。


#### 返回值说明

```json
{
  "result": "ok",
  "detail": {}
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `result` | string | ok 表示成功 |
| `detail` | object | 记录分页数据，结构以网关 data 为准 |


---

## 7. dbsheet.records_search

#### 功能说明


**前置条件**：对数据表有检索权限；`filter` 结构与操作符以接口约定为准。



#### 调用示例

最小检索：

```json
{
  "file_id": "string",
  "sheet_id": 1,
  "body": {
    "filter": {}
  }
}
```


#### 参数说明

- `file_id` (string, 必填): 多维表格文件 ID
- `sheet_id` (integer, 必填): 数据表 ID
- `body` (object, 必填): JSON 请求体，根级须含 filter

**body 根级必填（与 SkillHub 校验一致）**

| 字段 | 类型 | 说明 |
|------|------|------|
| `filter` | object | 筛选条件；内部字段（如 mode、criteria、字段 op 等）须抄录服务端「检索记录」文档 |

其它可与检索一并提交的字段（排序、分页等）以官方 POST body 为准。


#### 返回值说明

```json
{
  "result": "ok",
  "detail": {}
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `result` | string | ok 表示成功 |
| `detail` | object | 匹配记录集合 |


---

