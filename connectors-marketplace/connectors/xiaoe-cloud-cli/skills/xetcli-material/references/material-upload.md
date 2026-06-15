# 小鹅通素材上传命令参考

本文件只记录素材上传 Skill 开放的稳定命令 Ref。执行前可用 `xiaoe-cloud-cli schema <ref> --format json` 获取最新参数结构。

## 获取 COS 临时凭证

Ref: `materials.upload.tmp-credential-get`

```bash
xiaoe-cloud-cli materials upload tmp-credential-get --format json
xiaoe-cloud-cli schema materials.upload.tmp-credential-get --format json
```

用途：获取上传本地文件到腾讯云 COS 所需的临时凭证。

关键响应字段：

- `bucket`：COS bucket 名称前缀
- `cos_app_id`：COS AppID；上传 SDK 的 Bucket 使用 `<bucket>-<cos_app_id>`
- `region`：COS 地域
- `path`：上传路径前缀
- `tmp_secret_id` / `tmp_secret_key` / `session_token`：临时凭证，禁止展示给用户

## 注册素材

Ref: `communities.manage.material-upload`

```bash
xiaoe-cloud-cli communities manage material-upload --confirm --data '<json>' --format json
xiaoe-cloud-cli schema communities.manage.material-upload --format json
```

用途：本地文件上传 COS 后，将 COS URL 注册为小鹅通素材。

请求体稳定业务字段：

```json
{
  "app_id": "店铺 ID",
  "type": 1,
  "scene": "C端-移动端圈子->发布动态",
  "material_info": [
    {
      "title": "文件名",
      "url": "COS URL",
      "material_size": 12345
    }
  ]
}
```

视频素材（`type=3`）必须额外传唯一 `file_id`。

## 推荐封装脚本

优先使用仓库内脚本，避免在对话中手工处理 COS SDK 细节：

```bash
python3 scripts/xiaoe_material_upload.py '<本地文件路径>' 1
```

脚本输出示例：

```json
{
  "material_id": "m_xxx",
  "url": "https://...",
  "show_url": "https://...",
  "title": "cover.png",
  "type": 1,
  "type_label": "图片",
  "created_at": "2026-05-18 12:00:00"
}
```

如果上传结果要作为课程封面，使用 `url` 写入：

- `course.img_url`
- `course.learn_page_cover`
