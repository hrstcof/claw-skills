# 数据操作

## 1. sheet.get_range_data

#### 功能说明

获取指定工作表中某个矩形区域内的单元格数据。行列索引均为 0-based。



#### 调用示例

读取 A1:F11 区域：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "range": {
    "rowFrom": 0,
    "rowTo": 10,
    "colFrom": 0,
    "colTo": 5
  }
}
```


#### 参数说明

- `file_id` (string, 必填): 文件 ID
- `sheetId` (integer, 必填): 工作表 ID
- `range` (object, 必填): 查询范围
  - `rowFrom` (integer, 必填): 起始行（0-based）
  - `rowTo` (integer, 必填): 结束行
  - `colFrom` (integer, 必填): 起始列（0-based）
  - `colTo` (integer, 必填): 结束列

#### 返回值说明

```json
{
  "rangeData": [
    {
      "cellText": "广州",
      "originalCellValue": "广州",
      "rowFrom": 0,
      "rowTo": 0,
      "colFrom": 0,
      "colTo": 0,
      "numFormat": "G/通用格式",
      "isCellPic": false,
      "fmlaText": ""
    }
  ]
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `rangeData[].cellText` | string | 单元格显示文本 |
| `rangeData[].originalCellValue` | string | 原始值 |
| `rangeData[].rowFrom` | integer | 起始行 |
| `rangeData[].rowTo` | integer | 结束行 |
| `rangeData[].colFrom` | integer | 起始列 |
| `rangeData[].colTo` | integer | 结束列 |
| `rangeData[].numFormat` | string | 数字格式 |
| `rangeData[].isCellPic` | boolean | 是否为图片 |
| `rangeData[].fmlaText` | string | 公式文本 |


---

## 2. sheet.update_range_data

#### 功能说明

批量更新单元格选区数据，支持写值/公式、设置格式、合并单元格、写入图片。每项操作必须包含 `rowFrom`、`rowTo`、`colFrom`、`colTo`。



#### 操作约束

- **前置检查**：get_range_data 读取目标区域现有数据，确认覆盖范围
- **提示**：每项必须包含 rowFrom/rowTo/colFrom/colTo 四个坐标

#### 调用示例

写入值：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "opType": "formula",
      "rowFrom": 0,
      "rowTo": 0,
      "colFrom": 0,
      "colTo": 0,
      "formula": "Hello"
    }
  ]
}
```

设置格式：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "opType": "format",
      "rowFrom": 0,
      "rowTo": 0,
      "colFrom": 0,
      "colTo": 0,
      "xf": {
        "font": {
          "name": "微软雅黑",
          "dyHeight": 220,
          "bls": true,
          "color": {
            "type": 2,
            "value": 16777215
          }
        },
        "alcH": 2,
        "alcV": 1,
        "wrap": true
      }
    }
  ]
}
```

合并单元格：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "opType": "merge",
      "rowFrom": 2,
      "rowTo": 3,
      "colFrom": 0,
      "colTo": 3,
      "type": "MergeCenter"
    }
  ]
}
```

写入图片：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "opType": "picture",
      "rowFrom": 0,
      "colFrom": 1,
      "cellPicInfo": {
        "tag": "url",
        "url": "https://example.com/image.png"
      }
    }
  ]
}
```


#### 参数说明

- `file_id` (string, 必填): 文件 ID
- `sheetId` (integer, 必填): 工作表 ID
- `rangeData` (array[object], 必填): 操作列表，每项必须包含 `opType` 和坐标字段，详见下方 rangeData 字段表

**rangeData 每项字段：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `opType` | string | 是 | 操作类型（见下表） |
| `rowFrom` | integer | 是 | 起始行（0-based） |
| `rowTo` | integer | 是 | 结束行 |
| `colFrom` | integer | 是 | 起始列（0-based） |
| `colTo` | integer | 是 | 结束列 |
| `formula` | string | 否 | 值或公式（`formula` 类型时使用） |
| `xf` | object | 否 | 格式对象（`format` 类型时使用） |
| `type` | string | 否 | 合并类型（`merge` 类型时使用） |
| `cellPicInfo` | object | 否 | 图片信息（`picture` 类型时使用） |

**opType 操作类型：**

| opType | 说明 | 需要的字段 |
|--------|------|-----------|
| `formula` | 写值/公式 | `formula` |
| `format` | 设置格式 | `xf` |
| `merge` | 合并单元格 | `type` |
| `picture` | 写入图片 | `cellPicInfo` |

**merge type 合并类型：**`MergeCenter`（居中合并）/ `MergeAcross`（跨越合并）/ `MergeCells`（合并单元格）

**cellPicInfo 图片信息：**

```json
{
  "tag": "url",
  "url": "https://example.com/image.png"
}
```

**xf 格式对象：**

```json
{
  "font": {
    "name": "微软雅黑",
    "dyHeight": 220,
    "charSet": 134,
    "bls": false,
    "italic": false,
    "strikeout": false,
    "uls": 0,
    "sss": 0,
    "themeFont": 2,
    "color": {"type": 2, "value": 16777215}
  },
  "wrap": false,
  "shrinkToFit": false,
  "locked": true,
  "hidden": false,
  "alcH": 0,
  "alcV": 1,
  "indent": 0,
  "readingOrder": 0,
  "trot": 0,
  "dgLeft": 0,
  "dgRight": 0,
  "dgTop": 0,
  "dgBottom": 0,
  "numfmt": "G/通用格式",
  "fill": {
    "type": 1,
    "back": {"type": 2, "value": 4294967040},
    "fore": {"type": 255}
  }
}
```

- `alcH`：水平对齐（1=左, 2=居中, 3=右, 4=填充, 5=两端, 6=跨列, 7=分散）
- `alcV`：垂直对齐（0=上, 1=中, 2=下, 3=两端, 4=分散）
- `dgLeft/dgRight/dgTop/dgBottom`：边框线型（0=无, 1=细线, 2=中等, 3=虚线, 4=点线, 5=粗线, 6=双线, 7=细虚线）

**颜色 color 参数：**

| type | 说明 |
|------|------|
| `0` | ICV 颜色模式 |
| `1` | THEME 颜色主题 |
| `2` | ARGB 颜色模式 |
| `254` | 无颜色（用于背景） |
| `255` | 自动颜色（用于前景，如字体和边框） |


#### 返回值说明

```json
{}

```


---

## 3. sheet.delete_range

#### 功能说明

删除指定区域的行或列，删除后将其余内容上移或左移。
适用于 Excel（.xlsx）和智能表格（.ksheet）。


> 行列索引均为 0-based

#### 调用示例

删除行：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "rowFrom": 5,
      "rowTo": 5,
      "colFrom": 0,
      "colTo": 16383
    }
  ],
  "type": "etShiftUp"
}
```

删除列：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "rowFrom": 0,
      "rowTo": 1048575,
      "colFrom": 2,
      "colTo": 2
    }
  ],
  "type": "etShiftToLeft"
}
```


#### 参数说明

- `file_id` (string, 必填): 文件 ID
- `sheetId` (integer, 必填): 工作表 ID
- `rangeData` (array[object], 必填): 要删除的区域列表
  - `rowFrom` (integer, 必填): 起始行（删列时填 0）
  - `rowTo` (integer, 必填): 结束行（删列时填 1048575 覆盖整列）
  - `colFrom` (integer, 必填): 起始列（删行时填 0）
  - `colTo` (integer, 必填): 结束列（删行时填 16383 覆盖整行）
- `type` (string, 可选): 删除后移动方式

| type | 说明 |
|------|------|
| `etShiftUp` | 上移（删行时使用，默认） |
| `etShiftToLeft` | 左移（删列时使用） |


#### 返回值说明

```json
{}

```


---

## 4. sheet.add_row

#### 功能说明

在工作表已使用区域末尾追加一行数据，支持写入文本/公式和图片。
适用于 Excel（.xlsx）和智能表格（.ksheet）。


> 行列索引均为 0-based

#### 调用示例

追加一行（文本与图片）：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "rangeData": [
    {
      "opType": "formula",
      "col": 0,
      "formula": "值1"
    },
    {
      "opType": "formula",
      "formula": "值2"
    },
    {
      "opType": "picture",
      "col": 3,
      "cellPicInfo": {
        "width": -1,
        "height": -1,
        "tag": "url",
        "url": "https://example.com/image.png"
      }
    }
  ]
}
```


#### 参数说明

- `file_id` (string, 必填): 文件 ID
- `sheetId` (integer, 必填): 工作表 ID
- `rangeData` (array[object], 必填): 新行各列的数据，按列顺序追加至已使用区域末尾，详见下方 rangeData 字段表

**rangeData 每项字段：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `opType` | string | 是 | `formula`（文本/公式）或 `picture`（单元格图片） |
| `col` | integer | 否 | 列索引，不填则在上一元素列索引基础上 +1 |
| `formula` | string | 否 | 单元格内容（`opType` 为 `formula` 时填写） |
| `cellPicInfo` | object | 否 | 图片信息（`opType` 为 `picture` 时填写） |


#### 返回值说明

```json
{}

```


---

## 5. sheet.retrieve_record

#### 功能说明

遍历并筛选工作表中的记录，支持分页、条件筛选、文本搜索和去重。

**适用于**：Excel（.xlsx）和智能表格（.ksheet）


> 分页说明：通过 `page.page` 递增翻页，`total` 为结果总数。

#### 调用示例

基础遍历：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "range": {
    "rowFrom": 0,
    "rowTo": 50000,
    "colFrom": 0,
    "colTo": 10
  },
  "page": {
    "pageSize": 100,
    "page": 1
  },
  "ignoreHiddenCell": false,
  "showTotal": true,
  "Filter": {
    "condition": []
  }
}
```

复杂条件筛选：

```json
{
  "file_id": "string",
  "sheetId": 3,
  "range": {
    "rowFrom": 0,
    "rowTo": 50000,
    "colFrom": 0,
    "colTo": 10
  },
  "page": {
    "pageSize": 100,
    "page": 1
  },
  "showTotal": true,
  "Filter": {
    "condition": [
      {
        "col": 1,
        "info": [
          {
            "value": ">=10"
          },
          {
            "value": "<=100"
          }
        ],
        "mode": "AND"
      },
      {
        "col": 2,
        "info": [
          {
            "value": "=*关键词*"
          }
        ],
        "mode": "AND"
      }
    ],
    "search": [
      {
        "col": 3,
        "value": [
          "搜索值"
        ]
      }
    ],
    "duplicates": {
      "col": [
        0
      ]
    }
  }
}
```


#### 参数说明

- `file_id` (string, 必填): 文件 ID
- `sheetId` (integer, 必填): 工作表 ID
- `range` (object, 必填): 筛选区域，第一行默认为表头
- `page` (object, 可选): 分页参数，`pageSize` 默认 100，`page` 最小值 1
- `Filter` (object, 必填): 筛选条件，`condition` 为空数组时返回全部
- `ignoreHiddenCell` (boolean, 可选): 是否忽略隐藏单元格；默认值：`false`
- `showTotal` (boolean, 可选): 是否返回总数；默认值：`false`
- `optionCols` (array, 可选): 获取筛选结果后的选项列索引

**Filter.condition 筛选条件：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `condition[].col` | integer | 是 | 列索引（相对于 range） |
| `condition[].info` | array | 是 | 条件值列表 |
| `condition[].info[].value` | string | 是 | 筛选表达式（见筛选规则附录） |
| `condition[].mode` | string | 否 | 条件连接方式：`AND`（且，默认）或 `OR`（或） |
| `search` | array | 否 | 文本搜索条件 |
| `duplicates` | object | 否 | 去重配置，`col` 为去重列索引数组 |


#### 返回值说明

```json
{
  "rangeData": [
    {
      "cellText": "记录1",
      "colFrom": 0,
      "colTo": 0,
      "isCellPic": false,
      "numFormat": "G/通用格式",
      "originalCellValue": "记录1",
      "rowFrom": 1,
      "rowTo": 1
    }
  ],
  "resultType": 1,
  "total": 50
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `rangeData` | array | 筛选后的记录数据 |
| `resultType` | integer | 结果类型 |
| `total` | integer | 结果总数 |


---

## 6. sheet.get_attachment_url

#### 功能说明

获取文档内图片的下载地址，返回可用于引用的 `uploadId`（响应中的 `object_id`）。
用于在单元格图片或附件字段中引用。

接口：`POST /api/v3/office/file/{fileId}/attachment`（`multipart/form-data`）；`{fileId}` 为目标文件 ID，与表单字段一并提交。


> 请求需使用 `multipart/form-data` 提交上述字段

#### 调用示例

参数说明（multipart 字段）：

```json
{
  "filename": "image.png",
  "url": "https://example.com/image.png",
  "local_cover": "url"
}
```


#### 参数说明

- `filename` (string, 必填): 图片文件名
- `url` (string, 可选): 图片来源 URL
- `local_cover` (string, 可选): 来源类型；填 `url` 时配合 `url` 字段使用

#### 返回值说明

```json
{
  "result": "ok",
  "object_id": "1234567890",
  "extra_info": {
    "width": 600,
    "height": 400
  },
  "old_content_type": "image/jpeg",
  "new_content_type": "image/jpeg"
}

```

| 字段 | 类型 | 说明 |
|------|------|------|
| `result` | string | 结果状态，成功为 `ok` |
| `object_id` | string | 图片 uploadId，可用于单元格图片或附件引用 |
| `extra_info.width` | integer | 图片宽度 |
| `extra_info.height` | integer | 图片高度 |
| `old_content_type` | string | 原始内容类型 |
| `new_content_type` | string | 转换后内容类型 |

响应中的 `object_id` 即为图片的 `uploadId`，可在单元格图片（`cellPicInfo.uploadId`）或记录附件字段中引用。


---

