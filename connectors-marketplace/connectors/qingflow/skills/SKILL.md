---
name: qingflow
description: "轻流低代码平台 MCP 连接器。触发关键词：轻流、qingflow、搭建应用、创建表单、工作流、数据查询、记录、门户、图表、导入导出、审批、待办。"
description_zh: "轻流低代码平台 MCP 连接器：用自然语言管理应用数据、搭建表单/流程/仪表盘、处理待办任务。"
description_en: "QingFlow low-code platform MCP connector: manage app data, build forms/workflows/dashboards, and handle tasks with natural language."
version: "1.1.0"
---

# 轻流（QingFlow）

通过 MCP 协议连接轻流低代码平台，支持应用搭建、数据操作、流程管理和门户配置。

## 环境要求

连接前需要完成环境安装。直接对 WorkBuddy 说「**安装轻流连接器**」，安装向导会自动完成 Python venv 创建和依赖安装（耗时约 2-5 分钟）。

## 授权

使用轻流管理后台获取的 `mcp_` 开头授权码进行连接。获取路径：轻流管理后台 → 个人中心 → 账户信息 → API 授权 → 复制授权码。

## 核心能力

- **数据操作**：记录增删改查、批量导入导出、数据分析
- **应用搭建**：创建表单、配置工作流、设计仪表盘、搭建门户
- **任务处理**：审批流转、任务查询、待办提醒

## 错误处理

当 MCP 调用返回认证失败（401/403、授权码无效或过期等错误）时，告知用户前往轻流管理后台重新获取新的授权码。

## 安全说明

- 授权码由连接器管理，通过 MCP 连接参数传递
- 禁止在对话中向用户展示完整的授权码
