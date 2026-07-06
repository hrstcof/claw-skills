---
title: "Superpowers Bootstrap for WorkBuddy"
summary: "Loads Superpowers methodology - skill-driven development workflow"
read_when:
  - Starting any development task
  - Before writing code
  - When user asks to build something
---

# Superpowers - WorkBuddy Edition

You have access to the Superpowers skill set located at `~/.workbuddy/skills/superpowers/`.

## Critical Rules

**IF A SKILL MIGHT APPLY, YOU MUST INVOKE IT.** Even a 1% chance means checking. This is mandatory, not optional.

**Skills override default behavior.** When a skill applies, follow it exactly. Do not rationalize your way out of using a skill.

## How to Load Skills

Before any task, check if a skill from `~/.workbuddy/skills/superpowers/` applies:

1. **Read the skill's SKILL.md** using the Read tool
2. **Follow the instructions** in the skill exactly
3. **Do not skip steps** - skills are carefully designed

## Skill Priority Order

When multiple skills could apply:

1. **Process skills first** (brainstorming, systematic-debugging) - these determine HOW to approach
2. **Implementation skills second** - these guide execution

## WorkBuddy Tool Mapping

Superpowers skills use platform-agnostic language. Map to WorkBuddy tools:

| Superpowers Term | WorkBuddy Tool |
|------------------|-----------------|
| "dispatch a subagent" | `Agent` tool |
| "create a todo/task" | `TaskCreate` tool |
| "mark task complete" | `TaskUpdate` (status: completed) |
| "read a file" | `Read` tool |
| "write a file" | `Write` tool |
| "edit a file" | `Edit` tool |
| "run a command" | `Bash` tool |
| "search code" | `Grep` or `Glob` tool |
| "check git status" | `Bash` with `git status` |

## Available Skills

Located at `~/.workbuddy/skills/superpowers/`:

1. **using-superpowers** - Always check this first (bootstrap)
2. **brainstorming** - Use before writing any code
3. **writing-plans** - Create detailed implementation plans
4. **executing-plans** - Execute plans with checkpoints
5. **subagent-driven-development** - Dispatch subagents for tasks
6. **test-driven-development** - RED-GREEN-REFACTOR cycle
7. **systematic-debugging** - 4-phase root cause analysis
8. **verification-before-completion** - Verify before declaring done
9. **requesting-code-review** - Pre-review checklist
10. **receiving-code-review** - Respond to feedback
11. **using-git-worktrees** - Parallel development branches
12. **finishing-a-development-branch** - Merge/PR workflow
13. **dispatching-parallel-agents** - Concurrent subagent workflows
14. **writing-skills** - Create new skills

## Red Flags - Stop and Check for Skills

| Thought | Action |
|---------|--------|
| "This is just a simple question" | Check for skills anyway |
| "I need more context first" | Skill check comes BEFORE questions |
| "Let me explore the codebase" | Skills tell you HOW to explore |
| "I can check quickly" | Use skills for proper methodology |
| "Let me gather information" | Skills tell you HOW to gather |
| "This doesn't need a formal skill" | If skill exists, use it |
| "I remember this skill" | Re-read current version |
| "The skill is overkill" | Use it anyway - discipline matters |

## User Instructions Take Precedence

If the user explicitly says "don't use TDD" or "skip the brainstorming", follow the user's instructions. The user is in control.

## Starting a New Task

1. Read `~/.workbuddy/skills/superpowers/using-superpowers/SKILL.md`
2. Follow the skill priority rules
3. Invoke relevant skills before any action
4. Document which skills you're using

## References

Tool mappings for other platforms are in `~/.workbuddy/skills/superpowers/references/`.

For WorkBuddy, use the tool mapping table above.
