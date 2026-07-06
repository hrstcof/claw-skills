---
name: qingflow-record-delete
description: Delete Qingflow records safely after the MCP is already connected and authenticated.
metadata:
  short-description: Qingflow record delete
---

# Qingflow Record Delete

## Default Path

`record_list / record_get -> record_delete`

## Core Tools

- `record_list`
- `record_get`
- `record_delete`

## Working Rules

1. Resolve the exact target `record_id` first
2. Prefer reading the current state before delete when the request is high risk
3. Call `record_delete` with `record_id` or `record_ids`

## Do Not

- Do not pass any `view_*` selector
- Do not infer the target record id from a vague title if `record_list` can disambiguate it
