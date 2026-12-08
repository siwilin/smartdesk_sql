# Smart Desk role catalogue

Adapted from Data Project Agent Template 1.0.0. The main session coordinates;
seven registered roles do not mean seven simultaneous agents. At most two
subagents may be active, including any reviewer.

| Role | Smart Desk task | Editing zone when explicitly assigned |
| --- | --- | --- |
| coordinator | Bounded planning, only if delegated; usually handled by primary | PROJECT.md / NEXT.md |
| prompt-reviewer | One preflight per non-trivial delegation | None; read-only |
| source-ingestion | CSV provenance, import contracts, schema mapping | data/README.md or explicitly assigned ingestion scripts |
| data-modeling-metrics | PostgreSQL grain, joins, metrics, temporal coverage | Assigned sql/postgres/ files |
| quality-reproducibility | Deterministic validation and reproduction evidence | Assigned checks or audit documentation |
| statistical-reviewer | Denominators, coverage, descriptive versus causal claims | None; read-only |
| delivery-review | Independent substantive milestone review | None; read-only |

All roles inherit the authenticated model, use medium effort and standard speed.
Only one editor may own a file zone at a time; split individual files explicitly
if two roles could touch the same directory. The original Snowflake submission
is not an editing zone. Reviewers propose corrections; they do not implement them.
Database read-only access must be enforced separately from the filesystem sandbox.

Each assignment supplies an objective, minimal input allowlist, output, edit zone,
verification command, stop condition and escalation boundary. Responses contain
only concise findings, file/line references, actual checks and next action.
Do not delegate simple edits or rerun model checks for unchanged configuration.
No recursive delegation, publishing, schedules or authentication changes.
