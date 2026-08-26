---
name: skill-library-tidy
description: Audit, rename, fix frontmatter, deprecate, and index the user-level WorkBuddy skills library (`~/.workbuddy/skills/`). Use when the user wants to tidy, deduplicate, standardize, or build an index of their skills; or when a skill dir name disagrees with its `name` field, frontmatter is broken, or duplicates accumulate.
---

# Skill Library Tidy

Maintain the user-level WorkBuddy skill library without breaking the running assistant. The hard part is not the edits — it is avoiding the **rename lock** and the **trash-not-delete** discipline.

## When to use
- "整理/去重/规范一下我的技能库"
- A skill's directory name != its `name` field (e.g. Chinese dir, `skill_<hash>`, random long names)
- Broken frontmatter: missing `name`/`description`, empty `description`, duplicate keys, schema drift
- Need a `skills/README.md` index

## Golden rules
1. **Trash-not-delete**: never `rm` a skill or file in the user's home. Move junk to a backup dir (e.g. workspace `skill-library-backup/`) so it is reversible.
2. **One rename/move per command.** See the rename-lock gotcha below — this is the #1 way to fail.
3. **Scope**: only touch `~/.workbuddy/skills/` user-level dirs. Do NOT edit `plugins/cache/` built-in skills.
4. **Deprecation over deletion**: mark `status: deprecated` + `deprecated_by: <canonical>` and update cross-references; keep the file for backward compatibility.
5. **Complementary ≠ duplicate**: if two skills serve different slices of a domain, keep both and only clarify boundaries. Only deprecate a true superset/subset overlap.

## Workflow
1. **Inventory (read-only).** List dirs, parse each `SKILL.md` frontmatter, report: total dirs/functional skills, duplicate-purpose groups, dir-name≠name cases, broken frontmatter, root clutter. Use a Python script to extract `name` + `description` from every `SKILL.md` for accuracy.
2. **Decide renames** so every dir name == its `name` field. Forbid Chinese / random-hash / vague-long dir names.
3. **Decide frontmatter fixes**: required non-empty `name` + `description`; remove duplicate keys and non-standard keys (`description_zh/en`, double `version`, `license`); add missing `name`/`description` (some skills use H2 titles instead of frontmatter — convert).
4. **Decide deprecations** with the complementary/duplicate gate; update any references elsewhere (e.g. `superpowers/` lists implementation skills by name).
5. **Move root clutter** (stray zips, empty-shell dirs with no `SKILL.md`) to backup — NOT delete.
6. **Generate `skills/README.md`**: categorize all skills, one line each (`dir | name | purpose`), tag source `[官方]/[市场]/[自建]/[弃用]/[元]`, note deprecations and the standard constraints.

## Phase 2 operations — retirement & maintenance
Phase 2 turns the three "directions" from the spec doc into actionable discipline. Full text: `技能库运营工作流（阶段二）.md` (in the workspace that ran this skill). Summary:

**Retirement workflow (deprecated → actually removed).** Three gates, all required:
1. **Cooldown ≥ 30 calendar days** after `status: deprecated` is set; keep for backward-compat & rollback.
2. **Zero references**: grep the skill name across `~/.workbuddy/skills/`, `~/.workbuddy/MEMORY.md`, workspace memory, and conversation history; confirm nothing still points to it (esp. `superpowers/` index already repointed to canonical).
3. **User re-confirmation**: list the dir path(s) + backup destination before acting.
Then move (don't `rm`) to `skill-library-backup/retired-YYYYMMDD/`, update `README.md` index, keep backup ≥ 90 days before any physical delete (which also needs re-confirm + backup). Current deprecated item: `frontend-design` (deprecated 2026-08-20, cooldown to 2026-09-19).

**New-skill planning.** Require a gap argument; never build "just in case". Use the Chapter-3 template; draft dir + SKILL.md, activate only after user review. Candidate gaps (user-decision, not auto-built): (a) 申报材料审稿 skill (memory has 三件套分析/四步回复规约/已填申报书评价工作流, not yet a skill; boundary vs `gb9704-docx-review` which is GB/T 9704-specific); (b) 自动化运维 skill (task-config.json convention, Server酱 UTF-8 push pit, connector ENAMETOOLONG governance, automation status query). The three filings are paused, so priority is adjustable.

**Discovery/install/maintenance.**
- Prefer marketplace for official/brand (tencent-*, kdocs, mcdonalds) & generic skills; rename dir==name right after install. Self-build only for memory-specific exclusive workflows or when market lacks the skill. Never install a user-level duplicate of a capability that already exists built-in.
- Leave migration tracking files (`_bm_skillid_migration.json`, `.disable_to_model_invocation_migration.json`) and `.gitignore` untouched; note "系统文件，勿动" in README only.
- **Monthly audit**: first workday each month, or right after bulk connector/skill changes. Reuse the inventory + verification scripts below; check the 4 signal classes (dir≠name, broken frontmatter, near-duplicate, root clutter) and fix on sight. Also trigger on user reports of "skill misbehaving / duplicate capability / weird dir name".

## CRITICAL gotcha — rename lock
When you issue multiple `mv`/`Rename-Item` against `~/.workbuddy/skills/` subdirs **in one command**, the first succeeds and every subsequent one fails with `Permission denied`. Root cause: the WorkBuddy runtime rescans the skills dir on change and temporarily locks it.
- **Fix**: run exactly **one** rename/move per command; chain is unnecessary.
- **Chinese directory names**: `mv` in git bash also fails with permission denied on the Chinese name. Use PowerShell `Rename-Item -Path <src> -NewName <ascii> -Force` (PowerShell handles UTF-16 paths natively).

## Verification (run after edits)
Python script that, for each dir, parses frontmatter and flags: missing `SKILL.md`, missing/unparseable frontmatter, duplicate top-level keys, empty `description`, missing `name`, and prints any `status: deprecated` with its `deprecated_by`. Expect zero problems except `superpowers` (meta package, intentionally no root `SKILL.md`).

## Reference standard (SKILL.md)
- Frontmatter: `name` + `description` (non-empty) required; no duplicate keys; no non-standard keys.
- Naming: dir name == `name` field; ASCII only.
- Body: one-line purpose + use-case, then sections (capabilities / usage / boundaries / deps).
- Root `README.md` is the single discovery entry.
