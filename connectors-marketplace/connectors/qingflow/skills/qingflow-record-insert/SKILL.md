---
name: qingflow-record-insert
description: Create Qingflow records with a schema-first insert workflow after the MCP is already connected and authenticated.
metadata:
  short-description: Schema-first Qingflow record insert
---

# Qingflow Record Insert

## Default Path

`record_insert_schema_get -> record_insert(items) -> optional record_get/readback`

Default to batch-shaped insert. A single new record is `items` with one row.

## Core Tools

- `record_insert_schema_get`
- `record_insert`
- `record_member_candidates`
- `record_department_candidates`
- `file_upload_local`

## Working Rules

1. Start with `record_insert_schema_get`
2. Read `required_fields`, `optional_fields`, `runtime_linked_required_fields`, and `payload_template`
3. Inside every field bucket, read field-level `linkage` first when present; it is the canonical static hint for linked visibility, reference-driven auto fill, or formula-driven fields
4. Inside `optional_fields`, pay special attention to any field with `may_become_required=true`; these are writable fields that can become required when linked visibility or option-driven rules activate
5. Build `items` as `[{"fields": {...}}]`, where each `fields` map uses field titles from the insert schema
6. Treat `runtime_linked_required_fields` as required-but-not-directly-writable runtime/upstream dependencies, not as fields to hand-fill blindly
7. For `linkage.kind=logic_visibility`, read `sources` as upstream trigger fields and treat `role=manual_input_after_activation` as "fill this only after the upstream condition is satisfied"
8. For `linkage.kind=reference_fill`, prefer filling the source field first; treat target fields with `role=auto_fill_preferred` or `auto_fill_only` as reference-driven outputs rather than blind manual inputs
9. For `linkage.kind=formula_fill`, treat the field as formula/default-auto-fill driven unless the user explicitly asks to override it and the field is still writable
10. If insert succeeds and single-record detail/readback matters, prefer `record_get`; use `record_list(..., output_profile="normalized")` only for batch row-shaped normalized readback
11. Keep subtable payloads under the parent field as a row array
12. Member / department / relation fields may accept natural strings directly, such as `"张三"`, `"直销部"`, or `"海军军医大学"`; do not pre-query ids by default
13. If the write returns `status="needs_confirmation"`, stop and surface the candidates
14. Retry failed rows only with explicit ids / objects after the user confirms
15. Keep `verify_write=true` for production inserts
16. If post-write detail context matters, read `record_get.fields[]`, `media_assets.items[].local_path`, `file_assets.items[].local_path`, `file_assets.items[].extraction.text_path`, and `semantic_context`; `record_get` follows the frontend storage cookie redirect path for Qingflow attachments, so prefer local paths over remote URLs and do not expect legacy `data.normalized_record`
17. Treat nested schema shape as guidance, not a brittle contract; do not hard-code transient implementation details like optional nested `field_id` shape when composing inserts
18. For `partial_success`, read `created_record_ids`, then repair only the failed `items[].row_number` using `failed_fields`; never retry the whole batch after any row has `write_executed=true`

## Field Notes

- `searchable_fields` on relation fields defines the backend-native searchable columns
- `accepts_natural_input=true` means the field may accept a natural string before explicit id fallback
- `may_become_required=true` means the field is writable now, but may turn required after linked visibility or option rules activate
- `linkage.kind=logic_visibility` means the field is statically tied to linked visibility or option-driven rules
- `linkage.kind=reference_fill` means the field participates in reference-based auto fill or default matching logic
- `linkage.kind=formula_fill` means the field usually comes from formula/default auto-fill logic
- `linkage.sources` lists the upstream field titles that influence the current field
- `linkage.affects_fields` lists downstream field titles that may change when this field changes
- `linkage.role=auto_fill_only` means "normally do not hand-fill this unless the product explicitly requires it"
- `requires_upload=true` means upload the file first, then write the returned value
- `failed_fields[].next_action` tells the next repair step for that row

## CLI Pattern

Use a JSON array file:

```bash
qingflow record insert --app-key APP_KEY --items-file records.json --json
```

`records.json`:

```json
[
  { "fields": { "客户名称": "测试客户", "负责人": "张三" } }
]
```

## Do Not

- Do not skip `record_insert_schema_get`
- Do not invent missing required fields
- Do not flatten subtable leaf fields to the top level
- Do not pre-query or silently guess member / department / relation ids when a natural string is enough
- Do not retry a whole batch after `created_record_ids` is non-empty
- Do not bind logic to a transient nested schema serialization detail when the field title and parent table already identify the legal payload shape
