---
name: xiaoe-cloud-cli
version: "1.5.0"
description: "小鹅通 CLI（xiaoe-cloud-cli）：授权登录/登出/状态查询、课程业务管理，以及本地素材上传注册。当用户需要通过命令行处理小鹅通课程或素材业务时使用本技能。"
author: "Xiaoetong"
metadata:
  requires:
    bins: ["xiaoe-cloud-cli"]
  cliHelp: "xiaoe-cloud-cli --help"
---

# xiaoe-cloud-cli

小鹅通命令行工具，用于通过自然语言完成小鹅通课程业务操作。技能只描述稳定的业务场景和安全边界；具体命令参数、请求体结构和字段要求，以 `xiaoe-cloud-cli schema <ref> --format json` 的结果为准。

## 安装与初始化

使用前检查 CLI 是否可用：

```bash
command -v xiaoe-cloud-cli
xiaoe-cloud-cli version
```

未安装或版本校验失败时执行：

```bash
执行 cli.json 当前平台 init 命令；该命令通过 XIAOE_CONNECTOR_HOME 定位 connector 根目录下的 install.sh 或 install.ps1
```

安装完成后再次执行 `xiaoe-cloud-cli version` 校验。

默认安装位置：

- macOS / Linux：`$HOME/.workbuddy/binaries/node/cli-connector-packages/bin/xiaoe-cloud-cli`
- Windows：`$env:USERPROFILE\.workbuddy\binaries\node\cli-connector-packages\xiaoe-cloud-cli.exe`

安装脚本会更新默认配置文件的 `meta` 基础配置：

- macOS / Linux：`$HOME/.xiaoe-cloud/config.json`
- Windows：`$env:USERPROFILE\.xiaoe-cloud\config.json`

安装脚本会写入并启用 `meta.sources[0]`。默认远端 JSON 地址为 `https://assets.cdn.xiaoeknow.com/xiaoe-cloud-meta/xiaoe-cloud-ecosystem-capabilities.json`；如果需要替换新地址，在执行安装脚本前设置 `XET_META_URL` 或 `XIAOE_CLOUD_META_URL`。脚本会设置 `type: "url"`、`ttl: "0s"`、`enabled: true`。

## 认证

业务命令执行前必须确认授权状态：

```bash
xiaoe-cloud-cli auth status
xiaoe-cloud-cli auth online
xiaoe-cloud-cli auth logout
```

- 未登录或授权过期时，先引导用户完成 `auth online`
- `auth logout` 会清除本地凭证，执行前必须确认
- 不向用户展示 AccessToken、RefreshToken、Cookie 或本地凭证明文

## 业务范围

本技能聚焦课程与素材业务：

- 课程列表查询
- 课程详情查看
- 创建课程
- 查看课程结构（子课程、章节、小节）
- 课程资源关联所需的资源类型判断
- 训练营课程学员查询
- 通用资源学员查询
- 本地素材上传到 COS 并注册到素材库
- 使用本地图片作为课程封面

课程业务入口：[`skills/xetcli-course/SKILL.md`](xetcli-course/SKILL.md)

素材上传入口：[`skills/xetcli-material/SKILL.md`](xetcli-material/SKILL.md)

命令参考：

- [`skills/xetcli-course/references/commands.md`](xetcli-course/references/commands.md)
- [`skills/xetcli-material/references/material-upload.md`](xetcli-material/references/material-upload.md)

枚举事实源：[`skills/xetcli-course/references/enums.md`](xetcli-course/references/enums.md)

## 命令执行原则

1. **只使用已在技能中声明的业务场景和命令 Ref**
   - 不通过 `schema list` 或泛化搜索主动扩展能力范围
   - 如果用户请求超出本技能业务范围，明确说明当前技能不支持

2. **参数以 schema 为准**
   - 执行具体命令前，使用 `xiaoe-cloud-cli schema <ref> --format json` 获取最新参数结构
   - 根据 schema 判断必填字段、字段类型、默认值和请求体结构
   - Skill 文档只保留业务规则、稳定约束和常用示例，不复制完整接口字段

3. **只读命令显式只读**
   - 查询、列表、详情、学员查询使用 `--read-only`
   - 只读命令禁止携带 `--confirm`

4. **写操作先预演再确认**
   - 写操作先执行 `--dry-run`
   - 向用户展示业务含义、关键参数、影响对象和风险
   - 用户明确确认后才执行 `--confirm`

5. **输出面向业务**
   - 默认只展示用户关心的业务字段
   - 不展示完整 payload、内部字段、调试信息或命令细节，除非用户要求或排障需要
   - `--dry-run` 只能描述为“预演”，不能描述为“已完成”

## 常见错误

| 错误现象 | 原因 | 解决方案 |
|---------|------|---------|
| `xiaoe-cloud-cli: command not found` | CLI 未安装或 PATH 未生效 | 执行安装脚本并重新校验版本 |
| 授权状态为空或过期 | 尚未登录或本地凭证失效 | 执行 `xiaoe-cloud-cli auth online` |
| 缺少必填参数 | 用户未提供业务所需信息 | 明确列出缺失项并请求补充 |
| dry-run 失败 | 参数、权限或业务规则校验失败 | 展示关键错误并停止正式执行 |
