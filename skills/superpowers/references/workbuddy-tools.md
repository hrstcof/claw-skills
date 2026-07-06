# WorkBuddy Tool Mapping for Superpowers

This file maps Superpowers' platform-agnostic language to WorkBuddy's specific tool names.

## Action Mappings

### Subagent/Task Management

| Superpowers Instruction | WorkBuddy Tool | Notes |
|------------------------|-----------------|-------|
| "dispatch a subagent" | `Agent` | Use subagent_type for specialized agents |
| "create a todo/item" | `TaskCreate` | Create structured task list |
| "mark task complete" | `TaskUpdate` (status: completed) | |
| "list tasks" | `TaskList` | |
| "get task details" | `TaskGet` | |

### File Operations

| Superpowers Instruction | WorkBuddy Tool | Notes |
|------------------------|-----------------|-------|
| "read a file" | `Read` | |
| "write a file" | `Write` | |
| "edit a file" | `Edit` | Use old_string/new_string replacement |
| "search for files" | `Glob` | Pattern matching |
| "search file content" | `Grep` | Regex search |
| "list directory" | `Bash` with `ls` | |

### Code Execution

| Superpowers Instruction | WorkBuddy Tool | Notes |
|------------------------|-----------------|-------|
| "run a command" | `Bash` | Unix commands; use `PowerShell` for Windows-specific |
| "run in background" | `Bash` with run_in_background: true | |
| "check output" | `TaskOutput` | For background tasks |

### Search and Research

| Superpowers Instruction | WorkBuddy Tool | Notes |
|------------------------|-----------------|-------|
| "search the web" | `WebSearch` | |
| "fetch URL content" | `WebFetch` | |
| "search past conversations" | `conversation_search` | |

### Skills and Extensions

| Superpowers Instruction | WorkBuddy Tool | Notes |
|------------------------|-----------------|-------|
| "invoke a skill" | `Skill` | Load and execute a skill |
| "search for skills" | `Skill` with find-skills | |

### Git Operations

| Superpowers Instruction | WorkBuddy Approach | Notes |
|------------------------|-------------------|-------|
| "commit changes" | `Bash` with `git commit` | Follow project git workflow |
| "create branch" | `Bash` with `git checkout -b` | |
| "check status" | `Bash` with `git status` | |

## Skill-Specific Mappings

### brainstorming Skill

- "present design in sections" → Output sections sequentially, wait for user confirmation
- "save design document" → `Write` tool to create design doc

### test-driven-development Skill

- "write a failing test" → `Write` tool to create test file
- "run the test (watch it fail)" → `Bash` with test command
- "write minimal code" → `Edit` or `Write` to implement minimal solution
- "run the test (watch it pass)" → `Bash` with test command
- "refactor" → `Edit` tool with safety checks

### systematic-debugging Skill

- "identify root cause" → Analyze error messages, logs, code flow
- "verify fix" → `Bash` with test command or manual verification

### writing-plans Skill

- "break work into tasks" → `TaskCreate` for each task
- "specify exact file paths" → Use absolute paths in task descriptions
- "provide verification steps" → Include test commands in task descriptions

### subagent-driven-development Skill

- "dispatch fresh subagent per task" → `Agent` tool with specific prompt
- "two-stage review" → First check spec compliance, then code quality

## Important Notes

1. **Tool names are case-sensitive** - Use exact tool names as shown above
2. **Read before Write/Edit** - Always use `Read` tool before modifying files
3. **Batch independent operations** - Use multiple tool calls in one message when possible
4. **Check task list frequently** - Use `TaskList` to track progress
5. **Verify before declaring success** - Use `verification-before-completion` skill mindset

## Platform Differences from Claude Code

| Claude Code | WorkBuddy |
|-------------|-----------|
| `Skill` tool (built-in) | `Skill` tool (must be invoked) |
| Automatic skill loading | Manual skill loading via `Skill` tool |
| `TodoRead`/`TodoWrite` | `TaskCreate`/`TaskUpdate`/`TaskList` |
| `WebFetch` (built-in) | `WebFetch` tool (available) |
| Subagent dispatch via `Task` | Subagent dispatch via `Agent` |

## References

- Superpowers skills location: `~/.workbuddy/skills/superpowers/skills/`
- WorkBuddy built-in tools: See system prompt
- Skill creation guide: `~/.workbuddy/skills/superpowers/skills/writing-skills/SKILL.md`
