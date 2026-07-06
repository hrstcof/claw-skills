---
name: xetcli-material
version: "1.0.0"
description: "小鹅通素材上传 Skill：将本地图片、音频、视频、电子书或文档上传到 COS，并注册到小鹅通素材库；常用于课程封面和课程素材准备。"
author: "Xiaoetong"
---

# xetcli-material

用于把用户提供的本地文件上传为小鹅通素材。该能力来自已验证的 WorkBuddy 流程，但按 `xet-workbuddy-cli` 约定封装为独立 Skill：业务规则写在 Skill，接口结构以 `xiaoe-cloud-cli schema <ref> --format json` 为准。

## 适用场景

- 用户说“用这张图做封面”且提供了本地图片路径
- 上传课程素材：图片、音频、视频、电子书、文档
- 创建课程前，需要先把本地封面图转换成可写入 `course.img_url` / `course.learn_page_cover` 的 URL

## 命令 Ref

- 获取 COS 临时凭证：`materials.upload.tmp-credential-get`
- 注册素材：`communities.manage.material-upload`

参考：[`references/material-upload.md`](references/material-upload.md)

## 执行流程

1. 确认 `xiaoe-cloud-cli auth status` 已登录。
2. 确认本地文件存在，并根据用户意图选择素材类型。
3. 执行上传脚本：

   ```bash
   python3 scripts/xiaoe_material_upload.py '<本地文件路径>' <素材类型>
   ```

4. 读取脚本输出 JSON，向用户展示：素材 ID、URL、素材类型、创建时间。
5. 如果用于课程封面，把输出的 `url` 写入课程创建请求体的 `course.img_url` 和 `course.learn_page_cover`。

## 素材类型

| 值 | 类型 | 常见用途 |
|----|------|----------|
| 1 | 图片 | 课程封面、图文素材 |
| 2 | 音频 | 音频课素材 |
| 3 | 视频 | 视频课素材；注册时脚本会自动生成唯一 `file_id` |
| 4 | 电子书 | 电子书素材 |
| 5 | 文档 | 文档素材 |

## 安全与确认规则

- 本地文件上传属于写操作；如果用户只是在询问“能不能上传”，先说明流程，不要直接上传。
- 当用户明确要求上传某个本地文件时，可执行上传脚本；上传前至少展示文件名、类型和大小。
- 不输出 COS 临时密钥、SessionToken、AccessToken、RefreshToken 或本地凭证明文。
- 如果脚本提示缺少 COS SDK，按错误里的命令安装依赖后重试。

## 常见错误

| 错误现象 | 原因 | 处理 |
|---------|------|------|
| `未找到 xiaoe-cloud-cli` | CLI 未安装或 PATH 未生效 | 执行连接器初始化，即 `npm install -g --force xiaoe-cloud-cli` |
| `ip not in white list` | 当前网络 IP 不在小鹅通 OpenAPI 白名单 | 提示用户切换到白名单网络或更新后台白名单 |
| `缺少腾讯云 COS Python SDK` | 本地 Python 未安装 `cos-python-sdk-v5` | 执行错误提示中的 pip 安装命令 |
| 注册素材失败 | URL、权限或素材类型不符合接口要求 | 展示关键错误并停止，不要伪造素材 ID |

## References

- [`references/material-upload.md`](references/material-upload.md)
