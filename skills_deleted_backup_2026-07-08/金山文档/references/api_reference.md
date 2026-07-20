# 金山文档开放平台 API 参考手册

## 目录

1. [认证与凭证](#认证与凭证)
2. [用户信息](#用户信息)
3. [个人文档](#个人文档)
4. [应用文档](#应用文档)
5. [在线表格](#在线表格)
6. [轻维表](#轻维表)
7. [格式转换](#格式转换)
8. [文档内容提取](#文档内容提取)
9. [Webhook](#webhook)
10. [错误码](#错误码)

---

## 认证与凭证

### 获取 Access Token

```
POST https://developer.kdocs.cn/api/v1/oauth/access_token
```

**请求体：**
```json
{
  "app_id": "string",
  "app_secret": "string"
}
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "access_token": "string",
    "expires_in": 7200
  }
}
```

### 刷新 Access Token

```
POST https://developer.kdocs.cn/api/v1/oauth/refresh_token
```

---

## 用户信息

### 获取用户信息

```
GET https://developer.kdocs.cn/api/v1/user/info
Headers: Authorization: Bearer {access_token}
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "user_id": "string",
    "nickname": "string",
    "avatar_url": "string"
  }
}
```

### 获取临时凭证（免登）

```
POST https://developer.kdocs.cn/api/v1/user/temp_token
Headers: Authorization: Bearer {access_token}
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "token": "string",
    "expires_in": 3600
  }
}
```

---

## 个人文档

### 获取文档列表

```
GET https://developer.kdocs.cn/api/v1/file/list
Headers: Authorization: Bearer {access_token}
Query: folder_id (可选), flat (true/false)
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "files": [
      {
        "file_id": "string",
        "name": "string",
        "type": "doc/xls/ppt/img/folder",
        "size": 12345,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
      }
    ]
  }
}
```

### 创建文档

```
POST https://developer.kdocs.cn/api/v1/file/create
Headers: Authorization: Bearer {access_token}
Body: { "name": "string", "type": "doc/xls/ppt/folder", "parent_id": "string" }
```

### 上传文档

```
POST https://developer.kdocs.cn/api/v1/file/upload
Headers: Authorization: Bearer {access_token}
Body: multipart/form-data
```

### 获取下载地址

```
GET https://developer.kdocs.cn/api/v1/file/download
Headers: Authorization: Bearer {access_token}
Query: file_id
```

### 创建分享链接

```
POST https://developer.kdocs.cn/api/v1/file/share
Headers: Authorization: Bearer {access_token}
Body: { "file_id": "string", "link_type": "readonly/readwrite" }
```

### 重命名

```
POST https://developer.kdocs.cn/api/v1/file/rename
Headers: Authorization: Bearer {access_token}
Body: { "file_id": "string", "name": "string" }
```

### 移动文档

```
POST https://developer.kdocs.cn/api/v1/file/move
Headers: Authorization: Bearer {access_token}
Body: { "file_id": "string", "parent_id": "string" }
```

### 删除文档

```
DELETE https://developer.kdocs.cn/api/v1/file
Headers: Authorization: Bearer {access_token}
Body: { "file_id": "string" }
```

### 恢复/彻底删除

```
POST https://developer.kdocs.cn/api/v1/file/recycle/restore
POST https://developer.kdocs.cn/api/v1/file/recycle/delete
```

---

## 应用文档

应用文档 API 与个人文档类似，但作用于应用专属空间，支持版本控制。

### 版本管理

```
GET  /app/file/versions      - 获取历史版本列表
GET  /app/file/version       - 获取指定版本详情
POST /app/file/version/rollback - 回滚到指定版本
GET  /app/file/version/download - 下载指定版本
```

---

## 在线表格

### 获取 Sheet 列表

```
GET https://developer.kdocs.cn/api/v1/spreadsheet/sheets
Headers: Authorization: Bearer {access_token}
Query: file_id
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "sheets": [
      { "id": 0, "name": "Sheet1", "index": 0 },
      { "id": 1, "name": "Sheet2", "index": 1 }
    ]
  }
}
```

### 获取单元格数据

```
GET https://developer.kdocs.cn/api/v1/spreadsheet/data
Headers: Authorization: Bearer {access_token}
Query: file_id, sheet_id, range (如 A1:Z100)
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "range": "A1:C3",
    "values": [["标题1", "标题2", "标题3"], ["值1", "值2", "值3"]]
  }
}
```

### 获取图片资源

```
GET https://developer.kdocs.cn/api/v1/spreadsheet/images
Headers: Authorization: Bearer {access_token}
Query: file_id, sheet_id
```

---

## 轻维表

轻维表是金山文档的多维表格产品，提供类似数据库的操作能力。

### 获取数据表列表

```
GET https://developer.kdocs.cn/api/v1/base/tables
Headers: Authorization: Bearer {access_token}
Query: file_id
```

### 创建记录

```
POST https://developer.kdocs.cn/api/v1/base/records
Headers: Authorization: Bearer {access_token}
Body: { "table_id": "string", "fields": { "字段名": "值" } }
```

### 查询记录

```
GET https://developer.kdocs.cn/api/v1/base/records
Headers: Authorization: Bearer {access_token}
Query: table_id, filter (JSON格式筛选条件), page_size, page_token
```

**筛选条件示例：**
```json
{
  "conjunction": "and",
  "conditions": [
    { "field_name": "状态", "operator": "is", "value": "进行中" },
    { "field_name": "金额", "operator": "gt", "value": 1000 }
  ]
}
```

### 更新记录

```
PUT https://developer.kdocs.cn/api/v1/base/records
Headers: Authorization: Bearer {access_token}
Body: { "table_id": "string", "record_id": "string", "fields": { ... } }
```

### 删除记录

```
DELETE https://developer.kdocs.cn/api/v1/base/records
Headers: Authorization: Bearer {access_token}
Body: { "table_id": "string", "record_ids": ["id1", "id2"] }
```

### 字段管理

```
POST /base/fields   - 创建字段
PUT  /base/fields   - 更新字段
DELETE /base/fields - 删除字段
```

### 视图管理

```
GET  /base/views    - 获取视图列表
POST /base/views    - 创建视图
PUT  /base/views    - 更新视图
DELETE /base/views  - 删除视图
```

---

## 格式转换

格式转换为异步任务，需要轮询结果。

### 发起转换任务

```
POST https://developer.kdocs.cn/api/v1/convert/async
Headers: Authorization: Bearer {access_token}
Body: {
  "file_id": "string",
  "target_format": "pdf/docx/xlsx/pptx/jpg/png/txt"
}
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "task_id": "string",
    "status": "pending"
  }
}
```

### 查询转换结果

```
GET https://developer.kdocs.cn/api/v1/convert/result
Headers: Authorization: Bearer {access_token}
Query: task_id
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "status": "pending/processing/completed/failed",
    "result": {
      "file_id": "string",
      "download_url": "string"
    }
  }
}
```

---

## 文档内容提取

### 提取纯文本

```
POST https://developer.kdocs.cn/api/v1/extract/text
Headers: Authorization: Bearer {access_token}
Body: { "file_id": "string" }
```

**响应：**
```json
{
  "code": 0,
  "data": { "task_id": "string" }
}
```

### 查询提取结果

```
GET https://developer.kdocs.cn/api/v1/extract/result
Headers: Authorization: Bearer {access_token}
Query: task_id
```

**响应：**
```json
{
  "code": 0,
  "data": {
    "status": "pending/processing/completed/failed",
    "result": { "text": "string" }
  }
}
```

---

## Webhook

轻维表支持 Webhook 事件订阅。

### 订阅事件

```
POST https://developer.kdocs.cn/api/v1/base/webhook/subscribe
Headers: Authorization: Bearer {access_token}
Body: {
  "table_id": "string",
  "events": ["record.create", "record.update", "record.delete", "field.change"],
  "callback_url": "https://your-server.com/webhook"
}
```

### 查询订阅

```
GET https://developer.kdocs.cn/api/v1/base/webhook/subscriptions
```

### 取消订阅

```
DELETE https://developer.kdocs.cn/api/v1/base/webhook/subscribe
Body: { "subscription_id": "string" }
```

### Webhook 事件格式

```json
{
  "event": "record.create",
  "timestamp": "2024-01-01T00:00:00Z",
  "data": {
    "table_id": "string",
    "record_id": "string",
    "fields": { ... }
  }
}
```

---

## 错误码

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 10001 | 参数错误 |
| 10002 | 认证失败 |
| 10003 | 权限不足 |
| 10004 | 资源不存在 |
| 10005 | 频率限制 |
| 10006 | 服务器内部错误 |
| 20001 | 文件不支持该操作 |
| 20002 | 转换任务失败 |
| 30001 | 轻维表不存在 |
| 30002 | 字段类型错误 |

---

## 补充说明

- 所有 API 必须使用 HTTPS
- 请求体和响应均为 JSON 格式
- access_token 有效期 2 小时，需定期刷新
- 异步任务建议轮询间隔 1-2 秒
- 批量操作建议分批处理，避免超时
