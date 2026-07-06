---
name: qingflow-task-ops
description: Use Qingflow todo discovery, workflow task context, associated approval context, workflow logs, and unified task actions after the MCP is already connected and authenticated. Do not use this skill for record CRUD or final statistical analysis.
metadata:
  short-description: Qingflow task workflow context and actions
---

# Qingflow Task Ops

## Overview

This skill is for task workflow operations only.
Assumes MCP is connected, authenticated, and on the correct workspace.
Before executing, skim the shared maintenance baseline: [public-surface-sync.md](../qingflow-app-user/references/public-surface-sync.md).

## Default Paths

Use exactly one of these default paths:

1. Find target todos  
   `task_list`

2. Read one task context  
   `task_list -> exact target -> task_get`

3. Read associated approval context  
   `task_get -> task_associated_report_detail_get` or `task_workflow_log_get`

4. Execute workflow action  
   `task_list -> exact target -> task_get -> task_action_execute`

5. Execute a user-specified action on an already-clear target
   `task_list -> exact target -> (optional task_get) -> task_action_execute`

## Core Tools

- `task_list`
- `task_get`
- `task_action_execute`
- `task_associated_report_detail_get`
- `task_workflow_log_get`

## Supporting Tools

- `app_list`
- `app_search`

## Standard Operating Order

Use one of these two modes:

1. Recommendation mode
   1. Ensure auth exists
   2. Ensure workspace is selected
   3. Discover the exact target with `task_list`
   4. Read node context with `task_get`
   5. Before giving any approval recommendation, read `task_workflow_log_get`
   6. If `task_get` returns any `associated_reports`, read every visible report through `task_associated_report_detail_get`
   7. Give a recommendation only after reviewing node context, workflow log, and associated reports
   8. Wait for explicit user confirmation before `task_action_execute`

2. User-directed execution mode
   1. Ensure auth exists
   2. Ensure workspace is selected
   3. Discover the exact target with `task_list`
   4. If the target or action requirements are ambiguous, read `task_get`; otherwise go straight to `task_action_execute`
   5. Execute through `task_action_execute`
   6. After actions, report the exact `app_key`, `record_id`, `workflow_node_id`, executed action, and any warnings

## Task-Center Rules

- Use `task_list` for flat browsing
- `task_box` must be one of:
  - `todo`
  - `initiated`
  - `cc`
  - `done`
- `flow_status` must be one of:
  - `all`
  - `in_progress`
  - `approved`
  - `rejected`
  - `pending_fix`
  - `urged`
  - `overdue`
  - `due_soon`
  - `unread`
  - `ended`
- `task_list` is the only public task discovery path in this MCP surface
- `task_list --query` uses backend `searchKey` first; only when backend returns zero rows does MCP apply a local fallback match on normalized `app_name / workflow_node_name / app_key / record_id`
- Treat `task_id` as a locator only; the action primary key is `app_key + record_id + workflow_node_id`
- Default box usage:
  - `todo`: `task_list -> task_get -> task_workflow_log_get / task_associated_report_detail_get -> recommendation -> explicit user confirmation -> task_action_execute`
  - `initiated`: `task_list -> record_get`
  - `done`: `task_list -> record_get`
  - `cc`: `task_list -> record_get`
- Treat `initiated`, `done`, and `cc` primarily as list-plus-record-detail flows, not task action flows

## Workflow Usage Actions

- `task_get.capabilities.available_actions` is the source of truth for v1 executable actions
- Current public actions are:
  - `approve`
  - `reject`
  - `rollback`
  - `transfer`
  - `urge`
  - `save_only`
- Before any approve/reject/rollback/transfer recommendation, always review `task_workflow_log_get` when `task_get.visibility.audit_record_visible=true`
- If `task_get` returns visible `associated_reports`, review each one with `task_associated_report_detail_get`; do not rely on report summary alone
- Do not give an approval recommendation based only on `task_get`
- Do not execute `task_action_execute` until the user explicitly confirms the chosen action
- Exception: if the user has already explicitly authorized a concrete action on exact targets, you may execute directly after exact target resolution
- Avoid actions on ambiguous tasks or records
- Summarize the final action and the exact `app_key / record_id / workflow_node_id`
- `reject` requires `payload.audit_feedback`
- `save_only` requires non-empty `fields` and is only available when the backend exposes editable fields for the current node
- `task_action_execute` now distinguishes action execution from workflow continuation. Read `verification.runtime_continuation_verified` before claiming the workflow actually moved on.
- If `task_action_execute` returns `partial_success` with `WORKFLOW_CONTINUATION_UNVERIFIED`, report the action as sent but the downstream continuation as unverified.
- If `task_action_execute` returns `TASK_CONTEXT_VISIBILITY_UNVERIFIED` after a `46001`-style context loss, do not claim the task was already processed unless the workflow log or record state proves it.
- If `task_action_execute` returns `TASK_RUNTIME_CONSUMED_AFTER_ACTION`, treat that as a normal post-success state: the current node runtime was consumed, the workflow likely continued, and `46001` does not by itself mean the action failed

## Feedback Escalation

- If task capabilities, associated report detail, workflow log visibility, or action support still cannot satisfy the user's goal after reasonable use of this skill, summarize the exact gap in plain language.
- Ask whether the user wants you to submit product feedback.
- Only after explicit user confirmation, call `feedback_submit`.

## Response Interpretation

- `task_list` returns normalized todo rows and is the only default discovery path
- `task_list` may return `TASK_LIST_QUERY_FALLBACK_APPLIED`; this means backend search missed the query and MCP recovered the result through local exact-field fallback
- `task_get` returns node context summary, not full historical report data
- `task_associated_report_detail_get` may return either:
  - `result_type=view_list`
  - `result_type=chart_data`
- `task_workflow_log_get` returns workflow log detail only when the node grants log visibility
- A successful approve/reject/rollback/transfer may still lose the current-node runtime immediately; treat `record_state_readable=false + backend 46001` as a post-action runtime loss unless continuation verification says otherwise
- Treat `request_route` as the source of truth for live route debugging
- If only part of the requested work is completed, explicitly disclose which parts are done and which are not

## Resources

- Workflow and task usage actions: [references/workflow-usage.md](references/workflow-usage.md)
