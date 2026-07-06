---
name: xetcli-auth
description: 小鹅通 CLI 授权与安装 Skill - 检查命令、自动安装、浏览器授权登录、状态检查与登出
version: "1.1.0"
author: "Xiaoetong"
---

# XETCLI Auth Skill

本 Skill 负责 `xiaoe-cloud-cli` 的可用性与授权状态，所有业务领域在执行前都应先满足本 Skill 的检查要求。

## 可用工具

### check_cli - 检查 CLI 可用性

检查本机是否可执行 `xiaoe-cloud-cli`，并确认版本命令可用。

**参数说明**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|:----:|------|
| require_version | string | - | 期望版本；未提供时只检查命令可用性 |
| auto_install | boolean | - | 命令缺失时是否自动安装，默认 `true` |

**使用示例**：
- 执行业务动作前：调用 `check_cli`
- 用户反馈“命令不存在”：调用 `check_cli`，并允许自动安装

### install_cli - 安装 CLI

根据操作系统执行 `cli.json` 当前平台的 `init` 安装命令。当前 `init` 在 macOS、Linux 和 Windows 上统一使用 npm 全局安装：

```bash
npm install -g --force xiaoe-cloud-cli
```

安装环境需要 Node.js `>=16`。`--force` 用于覆盖旧脚本安装留下的同名二进制，确保 npm 能创建自己的命令 shim。Windows 下使用 npm 生成的 `xiaoe-cloud-cli.cmd` shim。

`init` 安装后会执行 `scripts/configure-xiaoe-cloud-cli.js` 写入 metadata discovery 配置。后续 `auth`、`status`、`unAuth` 与 marketplace npm 连接器保持一致，直接使用 npm 暴露的命令 shim。

**参数说明**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|:----:|------|
| platform | string | - | `macos`、`linux`、`windows`；未知时自动判断 |
| verify_after_install | boolean | - | 安装后是否再次验证版本，默认 `true` |

**使用示例**：
- macOS / Linux：执行 `cli.json` 当前平台 `init` 命令
- Windows：执行 `cli.json` 当前平台 `init` 命令

### auth_status - 检查授权状态

检查 CLI 是否已完成小鹅通授权，以及授权是否仍有效。

**参数说明**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|:----:|------|
| verbose | boolean | - | 是否展示详细诊断信息，默认 `false` |

**使用示例**：
- 执行业务写操作前：执行 `xiaoe-cloud-cli auth status`
- 用户问“我登录了吗”：调用 `auth_status`

### auth_online - 浏览器授权登录

引导用户通过浏览器完成小鹅通授权登录。

**参数说明**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|:----:|------|
| reason | string | - | 触发授权的原因，如“业务调用需要登录” |

**使用示例**：
- 授权缺失：执行 `xiaoe-cloud-cli auth online`
- Token 过期：提示用户重新授权后再继续业务动作

### auth_logout - 登出授权

清理 CLI 授权状态。

**参数说明**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|:----:|------|
| confirm | boolean | ✅ | 用户是否已确认登出 |

**使用示例**：
- 用户说“退出登录”：确认后执行 `xiaoe-cloud-cli auth logout`

## 注意事项

- 当提示缺少命令时，先检查并自动安装
- 安装完成后必须再次执行版本校验
- 当认证状态不明确时，先执行状态检查
- 当用户未授权或授权过期时，优先走浏览器授权
- 在认证状态不明确时，不直接进入业务写操作
- 所有业务调用仍必须遵循 `skills/SKILL.md` 的 CLI 调用纪律

## References

- `skills/xetcli-auth/references/installation-and-auth.md`
