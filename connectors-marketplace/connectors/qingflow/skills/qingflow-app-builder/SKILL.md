---
name: qingflow-app-builder
description: Build and configure Qingflow apps, forms, workflows, views, charts, portals, and packages after the MCP is already connected and authenticated.
metadata:
  short-description: Qingflow app building and configuration
---

# Qingflow App Builder

## Overview

This skill covers all Qingflow builder-side configuration.
Assumes MCP is connected, authenticated, and on the correct workspace.
Before executing, skim the shared maintenance baseline: [public-surface-sync.md](../qingflow-app-user/references/public-surface-sync.md).

## Default Paths

Use exactly one of these default paths:

1. Discover target app
   `app_list` or `app_search -> app_get`

2. Build / modify form schema (fields)
   `app_get -> app_schema_apply`

3. Configure form layout
   `app_get -> app_layout_apply`

4. Configure workflow
   `app_get -> app_flow_apply`

5. Configure views
   `app_get -> app_views_apply`

6. Configure charts / dashboards
   `app_get -> app_charts_apply`

7. Configure portal
   `app_get -> portal_apply`

8. Export / import app package
   `package_get -> package_apply`

9. Publish and verify
   `app_publish_verify`

## Core Tools

- `app_list`
- `app_search`
- `app_get`
- `app_schema_apply`
- `app_layout_apply`
- `app_flow_apply`
- `app_views_apply`
- `app_charts_apply`
- `app_custom_buttons_apply`
- `app_associated_resources_apply`
- `portal_apply`
- `package_get`
- `package_apply`
- `app_publish_verify`

## Working Rules

### Pre-flight

1. Always start with `app_list` or `app_search` to find the target app if `app_key` is unknown
2. Once the app is found, call `app_get` to read `data.editability` and `data.base_info`
3. Check `editability` before attempting any write:
   - `can_edit_app_base` — app name, icon, description
   - `can_edit_form` — schema and layout
   - `can_edit_flow` — workflow configuration
   - `can_edit_views` — view configuration
   - `can_edit_charts` — chart/dashboard configuration
4. If the user lacks editability for a requested operation, surface the limitation clearly

### Schema (Form Fields)

5. Use `app_schema_apply` to create or modify form fields
6. Before applying schema changes, describe the planned field structure to the user and wait for confirmation
7. Field properties to consider: type, title, required, visibility, default values, validation rules

### Layout

8. Use `app_layout_apply` to configure the form layout (field grouping, tabs, sections)
9. Layout changes are independent of schema changes — you can modify layout without touching fields

### Workflow

10. Use `app_flow_apply` to configure workflow nodes, transitions, and approval rules
11. Before applying workflow changes, describe the planned flow in plain language and wait for confirmation
12. Workflow changes may affect in-progress records — warn the user when applicable

### Views

13. Use `app_views_apply` to configure data views (filters, sorting, column display)
14. Use `patch_views` for partial updates to existing views; use `upsert_views` for creating or fully replacing views
15. When modifying views, prefer `patch_views` over `upsert_views` to avoid unintended overwrites

### Charts

16. Use `app_charts_apply` to create or modify charts and dashboards
17. Use `patch_charts` for partial updates; use `upsert_charts` for creation or full replacement
18. `app_charts_apply.visibility` is a base-only visibility update — use it when only visibility needs changing
19. Chart types may include: bar, line, pie, funnel, number-card, table-chart, etc.

### Custom Buttons & Associated Resources

20. Use `app_custom_buttons_apply` to configure custom action buttons
21. Use `patch_buttons` for partial updates; use `upsert_buttons` for creation or full replacement
22. Use `app_associated_resources_apply` to manage linked resources (forms, reports, etc.)
23. Use `patch_resources` for partial updates

### Portal

24. Use `portal_apply` to configure workspace portal pages
25. Portal edit mode may omit `sections` for base-info-only updates — only include sections when actually modifying portal content

### Package

26. Use `package_get` to export the current app configuration as a package
27. Use `package_apply` to import and apply a package to an app
28. The official package entry is `package_get` and `package_apply` — do not fall back to internal `package_create` / `package_attach_app`

### Publish

29. Use `app_publish_verify` to verify publish readiness and apply publish
30. Always run `app_publish_verify` after making configuration changes that need to take effect
31. Report the publish result clearly: success, warnings, or blocking issues

## Interaction Patterns

### Discovery-first

```
User: "帮我在请假应用中加一个'紧急程度'字段"
Action: app_search("请假") -> app_get(请假app_key) -> check can_edit_form ->
        app_schema_apply(添加字段) -> describe result
```

### Schema-before-write

```
User: "把客户管理的表单布局改成两栏"
Action: app_search("客户管理") -> app_get -> check can_edit_form ->
        app_layout_apply -> describe result
```

### Read-before-modify

```
User: "在审批流程中加一个总监审批节点"
Action: app_search -> app_get -> check can_edit_flow ->
        app_flow_apply -> describe new flow -> confirm -> apply
```

## Do Not

- Do not skip `app_get` before making configuration changes — always verify editability
- Do not assume field types or schema structure — read the current state first
- Do not make destructive changes without explicit user confirmation
- Do not use internal/low-level tools when public builder tools are available
- Do not apply workflow changes that affect in-progress records without warning the user
- Do not mix `patch_*` and `upsert_*` semantics — patch for partial, upsert for full
- Do not regress to `package_create` / `package_attach_app` as the default package story

## Resources

- Shared public-surface baseline: [public-surface-sync.md](../qingflow-app-user/references/public-surface-sync.md)
