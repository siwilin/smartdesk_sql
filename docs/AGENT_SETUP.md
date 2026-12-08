# Local Codex agent integration

Integrated on 2026-12-03 from Data Project Agent Template **1.0.0** into this
existing SQL portfolio. This is a reviewed subset, not a new-template installation.
The initial read was limited to the master README, implementation guide and
manifest; only relevant roles, instructions and validation helpers were read next.

## What changed

- Added [.codex/config.toml](../.codex/config.toml) and seven role layers in
  [.codex/agents](../.codex/agents/). Roles use project-specific Smart Desk guidance.
- Added [AGENTS.md](../AGENTS.md), [PROJECT.md](../PROJECT.md),
  [NEXT.md](../NEXT.md), [ROLES.md](ROLES.md) and bounded prompts.
- Copied [check_agents.py](../scripts/check_agents.py) and
  [validate_codex.py](../scripts/validate_codex.py) from the reviewed template.
- Appended a small workflow section to README and agent-runtime exclusions to
  .gitignore. Existing content was preserved. No existing agent config was present.
- [TEMPLATE_ORIGIN.json](../TEMPLATE_ORIGIN.json) pins source and installed hashes
  for the ten imported files. Role instructions are intentionally adapted; the
  registry and validator scripts are copied without semantic changes.

The baseline commit was `6a7c66ba073b77074837721bade69d853a8f0bbb` and the tracked
working tree was clean. No installer, global configuration, master template,
existing SQL, data or analytical documentation was modified. No source data,
environments, secrets, logs, histories or unrelated domain context were copied.
The template's installer, domain guides, schedules guide and installer test suite
were intentionally not installed: they are unnecessary for this existing project.

## Execution evidence

| Check | Result | What it establishes |
| --- | --- | --- |
| Template registry validator | PASS | Seven roles, distinct contained paths, two-child cap, medium effort, standard speed, three read-only reviewers |
| Native strict Codex startup | PASS, CLI 0.173.0-alpha.4.1 | Installed parser accepts this project configuration |
| Selected master file SHA-256 comparison | PASS, 10 files | Imported master source files were not changed |
| Existing tracked file SHA-256 comparison | PASS, 9 untouched files | SQL and pre-existing analytical documentation preserved |
| Existing-file diff review | PASS | README and .gitignore changes are append-only |
| `git diff --check` | PASS | No whitespace errors in the tracked diff |
| Live registered-agent execution | NOT RUN | No spawn or loaded-role runtime evidence claimed |
| SQL/database checks | NOT RUN | No new analytical evidence claimed |

The two validators ran with the existing Python 3.14.0 executable and standard
library only. No packages or virtual environment were installed. The native helper
uses `--strict-config` with `app-server --print-startup-config` and process-only
trust for this root; it does not persist trust, run an LLM task or change login.
Python needed execution outside the tool sandbox; validation then completed.

## Revalidate after configuration changes

From the project root, using the existing Python installation:

```powershell
& 'C:/Users/cared/AppData/Local/Programs/Python/Python314/python.exe' -B scripts/check_agents.py
& 'C:/Users/cared/AppData/Local/Programs/Python/Python314/python.exe' -B scripts/validate_codex.py
```

The helper discovers the installed CLI. For portability, any Python 3.11+ can run
these standard-library tools. If discovery fails, pass `--codex-exe` with the actual
installed executable. Do not copy runtimes from another project or alter login.
The validated CLI was the executable bundled in VS Code extension
`openai.chatgpt-26.1123.101703-win32-x64`.

## Activation and consumption controls

Open a **new Codex session in this project** after modifying role configuration.
If the host requests project trust, review it interactively. Do not assume a running
session has reloaded roles. The main session handles simple tasks; before each
non-trivial delegation it uses `prompt-reviewer` once. At most two active children
and one editor per zone are allowed. Replies stay brief: findings, references,
checks and next action. Use deterministic tools for arithmetic and validation.

No model execution test is necessary to repeat this parser check. If a future task
requires proving native role use, retain exact native spawn/type evidence and the
loaded instructions, not just a similarly named chat or a model's PASS statement.
Configuration validity and role execution remain separate statuses.

Medium effort and standard service tier are local settings. No model ID, account,
provider, authentication method, billing option or global setting is overridden.
No task is scheduled and these changes are not committed or published.

Native role paths and concurrency keys were cross-checked against the
[official configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).
