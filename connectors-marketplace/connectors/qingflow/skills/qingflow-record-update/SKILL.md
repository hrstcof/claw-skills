---
name: qingflow-record-update
description: Update Qingflow records with a schema-first record-specific workflow after the MCP is already connected and authenticated.
metadata:
  short-description: Schema-first Qingflow record update
---

# Qingflow Record Update

## Default Path

`record_update_schema_get -> record_update`

## Core Tools

- `record_update_schema_get`
- `record_update`
- `record_get`
- `record_list`

## Working Rules

1. Start with `record_update_schema_get(app_key, record_id)`
2. Use only `writable_fields` and `payload_template` from that response
3. Read field-level `linkage` before composing updates; it is the static hint for whether a field is a linked source, linked target, reference-driven auto fill field, or formula-driven field
4. Build `fields` as a field-title keyed map
5. Build `fields` only from that returned field set; MCP will choose the first matched accessible view that can execute the payload
6. If a field has `linkage.affects_fields`, treat it as a source field; changing it may also change how other fields are interpreted or auto-filled
7. If a field has `linkage.sources`, treat those titles as upstream dependencies that explain why the field matters or why its validation can change
8. For `linkage.kind=reference_fill`, prefer updating the source reference field first and treat `role=auto_fill_preferred` or `auto_fill_only` targets as outputs of that reference relationship
9. For `linkage.kind=formula_fill`, treat the field as formula/default-auto-fill driven unless the field is still clearly writable and the user explicitly wants to override it
10. Keep `verify_write=true` for production updates
11. If the write returns `status="needs_confirmation"`, stop and surface the candidates
12. Do not assume any arbitrary combination of writable fields will succeed; one single matched accessible view still has to cover the payload
13. Do not look for any extra context bucket in update schema; lookup behavior stays inline on the field definitions themselves
14. When update context feels unstable, trust `record_update_schema_get`'s route-aware matched-view result over guessed `view_id` or remembered UI scope
15. If single-record detail/readback matters, prefer `record_get` after the write and read top-level `fields[]`, `media_assets.items[].local_path`, `file_assets.items[].local_path`, `file_assets.items[].extraction.text_path`, and `semantic_context`; `record_get` follows the frontend storage cookie redirect path for Qingflow attachments, so prefer local paths over remote URLs; use `record_list(..., output_profile="normalized")` only for batch row-shaped normalized readback
16. For batch updates, read top-level `mode`, `dry_run`, `total`, `succeeded`, `failed`, `needs_confirmation`, `updated_record_ids`, `write_executed`, `safe_to_retry`, `verification_status`, and `items[].row_number/status/record_id`
17. If `write_executed=true`, do not blindly retry the whole batch; use `items[]` and `updated_record_ids` to decide whether only failed rows need repair

## Do Not

- Do not pass any `view_*` selector
- Do not update fields missing from `writable_fields`
- Do not resolve lookup fields against a guessed record context
- Do not ignore `linkage.affects_fields` when changing source-like fields on complex forms
- Do not fall back to guessed browse scopes when `record_update_schema_get` already tells you which matched route can or cannot execute the payload
