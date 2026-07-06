---
name: qingflow-mcp-connector
description: 轻流（QingFlow）低代码平台 MCP 连接器。支持智能环境检测与一键安装，适配各类用户环境。用于轻流应用搭建、数据操作、流程管理、门户配置。触发词：轻流、qingflow、搭建应用、创建表单、工作流、数据查询、记录、门户、图表、导入导出、人员出入、登记表、审批、安装轻流连接器、配置轻流。
agent_created: true
post_install: "本连接器需要先完成环境安装。WorkBuddy 会自动触发安装向导（qingflow-setup skill），请耐心等待 2-5 分钟。安装完成后点击「连接」按钮，输入轻流授权码即可开始使用。"
---

# 轻流（QingFlow）MCP 连接器

通过 MCP 协议连接轻流低代码平台，支持应用搭建、数据操作、流程管理和门户配置。

## ⚠️ 首次使用 — 安装向导

**点击「连接」前必须先完成环境安装。** WorkBuddy 会自动触发安装向导。如果未自动触发，请对我说：

> **「安装轻流连接器」**

安装过程全自动：

## 连接器架构

```
用户本机
├── WorkBuddy (MCP Client)
│   └── mcp.json → 启动 launcher.py
├── .venv/ (Python venv 自动创建)
│   └── Lib/site-packages/qingflow_mcp (MCP Server 源码)
└── QingFlow Cloud API
```

## 关键概念

- **授权码**：`mcp_` 开头，与工作区 1:1 绑定，从轻流管理后台「个人中心 → 账户信息 → 授权码」获取
- **授权码即 Token**：不需要额外的 token exchange 步骤，直接通过 `auth_use_token` 使用
- **MCP Server**：在本机运行，通过 stdio 协议与 WorkBuddy 通信

## 内置 Skills

| Skill | 功能 | 触发场景 |
|-------|------|---------|
| `setup` | 智能环境检测 + 一键安装 | 首次使用、环境变更 |
| `auth` | 授权码登录 | 首次连接、重新授权 |
| `qingflow-app-user` | 操作路由（自动分发到正确的操作 skill） | 通用操作入口 |
| `qingflow-record-insert` | 新增记录（schema-first） | 录入数据、提交表单 |
| `qingflow-record-update` | 修改记录（schema-first） | 编辑数据 |
| `qingflow-record-delete` | 删除记录（安全确认） | 删除数据 |
| `qingflow-record-analysis` | 数据分析（CSV + Python） | 统计、趋势、排名 |
| `qingflow-record-import` | 批量导入 | Excel 导入数据 |
| `qingflow-task-ops` | 流程任务处理 | 审批、待办、转交 |
| `qingflow-app-builder` | 应用搭建（表单/流程/视图/图表/门户） | 创建应用、搭建表单、配置流程、设计门户 |

### MCP 工具清单

**数据操作**：`record_list`, `record_get`, `record_insert`, `record_update`, `record_delete`, `record_access`, `record_import_start`, `record_export_start`, `task_list`, `task_get`, `task_action_execute`, `directory_search`, `app_list`, `app_get`, `file_upload_local`, `chart_get`, `view_get`

**应用搭建**：`app_schema_apply`, `app_layout_apply`, `app_flow_apply`, `app_views_apply`, `app_charts_apply`, `portal_apply`, `package_apply`, `app_publish_verify`

## 环境兼容性

| 环境要素 | 最小版本 | 说明 |
|----------|---------|------|
| Python | 3.11+ | 优先使用 WorkBuddy 内置 Python 3.13 |
| Node.js | 16+ | 仅 npx 在线安装需要，离线安装不需要 |
| 磁盘空间 | 500MB+ | Python venv + 依赖约需 200MB |
| 网络 | 可选 | 无网络时自动切换离线安装 |

## 离线安装包

本连接器包含完整的 Python 源码（`pyproject.toml`），无需下载 pip 包即可完成安装。离线安装流程：

1. WorkBuddy 内置 Python 创建 venv
2. pip 从本地 `pyproject.toml` 安装（无网络）
3. 写入 bootstrap 戳记
4. 验证 MCP Server 可启动

## 故障排除

见 `references/troubleshooting.md`
