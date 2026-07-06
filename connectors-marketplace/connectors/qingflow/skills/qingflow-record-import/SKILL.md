---
name: qingflow-record-import
description: Explain and operate Qingflow file-based bulk import after the MCP is already connected and authenticated.
metadata:
  short-description: Qingflow bulk import workflow and troubleshooting
---

# Qingflow Record Import

## Default Path

`app_get -> record_import_schema_get -> record_import_template_get -> record_import_verify -> (optional authorized repair) -> record_import_start -> record_import_status_get`

## Core Tools

- `app_get`
- `record_import_schema_get`
- `record_import_template_get`
- `record_import_verify`
- `record_import_repair_local`
- `record_import_start`
- `record_import_status_get`

## Working Rules

1. Inspect `app_get.data.import_capability` first
2. Read `record_import_schema_get` before touching the file when column meaning is unclear
3. Keep official headers unchanged
4. Verify before start
5. Only repair a file after explicit user authorization
6. Read back one imported sample after success
