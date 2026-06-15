---
name: xetcli-course
version: "1.4.0"
description: "小鹅通课程业务 Skill：围绕课程查询、创建、详情、课程结构、课程资源与学员查询组织业务场景；具体 CLI 参数和调用结构通过项目内 CLI 的 schema 命令按 Ref 动态获取。"
author: "Xiaoetong"
---

# xetcli-course

小鹅通课程业务技能。这里描述用户意图、业务流程、安全规则和稳定约束；具体命令参数、字段结构和请求体由 `xiaoe-cloud-cli schema <ref> --format json` 决定。

## 适用场景

- 查询课程列表
- 查看课程详情
- 创建课程
- 查看课程下的子课程、章节和小节结构
- 判断课程资源类型并关联已有资源
- 查询训练营课程学员
- 查询图文、音频、视频、直播、电子书等资源学员

## 核心业务对象

- **课程**：课程或训练营对象，通常使用 `resource_id` 标识
- **子课程**：课程下的一级结构分组
- **章节**：课程内的结构节点，通常使用 `chapter_id` 标识
- **小节 / 任务**：课程内关联学习资源的单元，通常使用 `task_id` 或 `sub_course_id` 标识
- **课程资源**：图文、音频、视频、直播、电子书、AI 互动课等可学习内容
- **学员**：拥有课程或资源权益的用户

## 业务场景

### 查询课程列表

用于用户想查找课程、筛选课程或定位课程 ID。

- 命令 Ref：`courses.catalog.list`
- 执行方式：只读
- 参考：[`references/commands.md#课程列表`](references/commands.md#课程列表)

### 查看课程详情

用于用户想了解某门课程的基础信息、售卖状态、学员数、小节数或管理后台链接。

- 命令 Ref：`courses.camp.term`
- 执行方式：只读
- 参考：[`references/commands.md#课程详情`](references/commands.md#课程详情)

### 创建课程

用于用户明确要创建新课程时。创建前必须收集课程标题和售卖类型等必要业务信息。

- 命令 Ref：`courses.training_pro.create`
- 执行方式：写操作，必须 `--dry-run` → 用户确认 → `--confirm`
- 用户提供本地封面图时，先调用 [`../xetcli-material/SKILL.md`](../xetcli-material/SKILL.md) 上传图片，再把返回 URL 写入封面字段
- 参考：[`references/commands.md#创建课程`](references/commands.md#创建课程)

### 查看课程结构

用于用户要查看、选择或定位课程下的子课程、章节、小节。

- 子课程列表 Ref：`courses.catalog.subcourses`
- 章节/小节结构 Ref：`courses.catalog.chapters`
- 执行方式：只读
- 参考：[`references/commands.md#课程结构`](references/commands.md#课程结构)

### 课程资源关联

用于用户要把已有图文、音频、视频、直播等资源作为课程小节使用。

- 资源类型与 ID 前缀必须引用：[`references/enums.md`](references/enums.md)
- 如果用户只提供资源名称，应先让用户补充可稳定定位的资源 ID
- 不在 Skill 中硬编码资源创建接口字段；如需创建资源，必须使用已声明的命令 Ref 和 schema

### 查询学员列表

用于查询训练营课程或通用资源下的学员。

- 训练营学员 Ref：`courses.camp.pro-students`
- 通用资源学员 Ref：`courses.learning.students`
- 执行方式：只读
- 参考：[`references/commands.md#学员列表`](references/commands.md#学员列表)

## 执行规则

- 执行命令前，先根据场景选定 `references/commands.md` 中声明的 Ref
- 用 `xiaoe-cloud-cli schema <ref> --format json` 获取最新参数结构
- 根据 schema 和用户输入补齐必填业务字段
- 如果必填业务字段缺失，先问用户，不要自行猜测
- 只读场景使用 `--read-only`
- 写操作必须先 `--dry-run`，用户明确确认后再 `--confirm`
- 输出时展示业务含义，不默认展示内部字段、payload 或命令细节

## 枚举规则

课程领域所有枚举翻译都引用：[`references/enums.md`](references/enums.md)

不得在业务场景说明中重复定义同一枚举。

## 不支持的请求

如果用户请求不在本 Skill 的业务场景或 `references/commands.md` 声明的 Ref 中：

1. 说明当前技能不支持该操作
2. 不通过泛化 schema 搜索扩展能力
3. 不猜测命令或接口路径

## References

- [`references/commands.md`](references/commands.md)
- [`references/enums.md`](references/enums.md)
