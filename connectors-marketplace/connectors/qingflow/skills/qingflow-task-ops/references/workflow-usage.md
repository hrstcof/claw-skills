# Workflow and Task Usage Actions

Use these when the user is operating inside an existing process, not redesigning it.

Examples:

- add a comment to a record
- approve or reject a workflow task
- transfer a task
- roll back a task
- list todo, initiated, done, or cc tasks
- inspect workload by worksheet or workflow node
- urge a pending task

Rules:

- if the user starts from inbox, todo, workload, cc, or bottleneck language, use `task_*` first
- use `task_summary` for headline counts
- use `task_list` for flat browsing
- use `task_facets` when worksheet or workflow-node buckets matter
- treat task counts as task-center counts, not record counts
- switch to `record_get` only after locating the exact business record behind a task
- identify the exact target first
- for approve or reject, identify the exact `workflow_node_id` first; prefer task-center results or current audit info, then use `task_approve` or `task_reject`
- avoid usage-side workflow actions on ambiguous records
- summarize the final action and target task ids or record ids

