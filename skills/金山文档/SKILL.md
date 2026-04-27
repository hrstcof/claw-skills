---
name: 金山文档
description: 金山文档开放平台 API 集成，支持文档管理、在线表格、轻维表、格式转换、Webhook等操作。当用户提到金山文档、WPS云文档、云文档操作、文档API、在线表格API、轻维表、WPS协作，或需要实现文档的创建/读取/编辑/分享/转换等功能时使用此技能。
metadata:
  {
    "openclaw":
      {
        "emoji": "📊",
        "requires": { "env": ["KDOCS_APP_ID", "KDOCS_APP_SECRET"] },
      },
  }
allowed-tools: 
disable: true
---

# 金山文档开放平台

面向金山文档开放平台（developer.kdocs.cn）的 API 集成技能，支持个人文档、应用文档、在线表格、轻维表、格式转换、Webhook 等完整操作。

## 前提条件

### 1. 注册开发者账号

访问 [金山文档开放平台](https://developer.kdocs.cn) 注册账号并完成开发者认证。

### 2. 创建应用获取凭证

1. 在开放平台创建应用，获得 `App ID` 和 `App Secret`
2. 将凭证配置到环境变量：
   ```bash
   export KDOCS_APP_ID="your_app_id"
   export KDOCS_APP_SECRET="your_app_secret"
   ```
   或在对话中让用户提供凭证（临时使用，不持久化）

### 3. 获取 Access Token

API 调用前必须先获取 access_token：

```bash
curl -X POST "https://developer.kdocs.cn/api/v1/oauth/access_token" \
  -H "Content-Type: application/json" \
  -d '{
    "app_id": "your_app_id",
    "app_secret": "your_app_secret"
  }'
```

响应示例：
```json
{
  "code": 0,
  "data": {
    "access_token": "xxxxx",
    "expires_in": 7200
  }
}
```

> **注意**：access_token 有效期 2 小时，过期需重新获取。

## API 基础配置

| 配置项 | 值 |
|--------|-----|
| Base URL | `https://developer.kdocs.cn/api/v1` |
| 认证方式 | Bearer Token (access_token) |
| 协议 | HTTPS |
| Content-Type | application/json |

## 核心功能模块

详见 `references/api_reference.md` 获取完整 API 文档。

### 1. 用户信息

- `GET /user/info` - 获取当前用户信息
- `POST /user/temp_token` - 获取临时凭证（免登）
- `DELETE /user/temp_token` - 取消临时凭证

### 2. 个人文档

- `GET /file/list` - 获取文档列表（支持目录/扁平化）
- `POST /file/create` - 创建空白文档/文件夹
- `POST /file/upload` - 上传本地文档
- `GET /file/download` - 获取下载地址
- `POST /file/share` - 创建分享链接
- `POST /file/rename` - 重命名
- `POST /file/move` - 移动文档
- `DELETE /file` - 删除到回收站
- `GET /file/recycle` - 查询回收站

### 3. 在线表格

- `GET /spreadsheet/sheets` - 获取 Sheet 列表
- `GET /spreadsheet/data` - 获取单元格数据
- `GET /spreadsheet/images` - 获取图片资源

### 4. 轻维表（多维表格）

- `GET /base/tables` - 获取数据表列表
- `POST /base/records` - 创建记录
- `GET /base/records` - 查询记录（支持复杂筛选）
- `PUT /base/records` - 更新记录
- `DELETE /base/records` - 删除记录
- `POST /base/webhook/subscribe` - 订阅 Webhook 事件

### 5. 格式转换

- `POST /convert/async` - 发起异步转换任务
- `GET /convert/result` - 查询转换结果

支持格式：JPG, PNG, PDF, TXT, DOCX, PPTX, XLSX

### 6. 文档内容提取

- `POST /extract/text` - 提取纯文本
- `GET /extract/result` - 查询提取结果

## 常用工作流

### 工作流 1：读取在线表格数据

1. 获取 access_token
2. 调用 `GET /spreadsheet/sheets` 获取 Sheet 信息
3. 调用 `GET /spreadsheet/data?sheet_id=xxx&range=A1:Z100` 获取数据

### 工作流 2：操作轻维表

1. 获取 access_token
2. 调用 `GET /base/tables` 获取数据表 ID
3. 根据需求调用记录的 CRUD 接口

### 工作流 3：文档格式转换

1. 获取 access_token
2. 调用 `POST /convert/async` 提交转换任务
3. 轮询 `GET /convert/result` 直到完成

## 参考文档

- 完整 API 文档：`references/api_reference.md`
- 开放平台地址：https://developer.kdocs.cn

## 注意事项

1. **Token 管理**：access_token 有效期 2 小时，建议实现自动刷新
2. **异步任务**：格式转换、内容提取等为异步任务，需轮询结果
3. **权限控制**：确保应用已申请所需权限范围
4. **限流限制**：注意 API 调用频率限制
5. **安全存储**：不要在代码中硬编码凭证，使用环境变量
