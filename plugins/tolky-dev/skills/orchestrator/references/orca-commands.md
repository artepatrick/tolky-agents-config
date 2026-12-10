# Orca commands

Orca shows each worker in a tab of a workspace. The user answers its prompts and can stop it, and Orca wakes the coordinator with its result. The `orchestrator` skill sets the policy; this file names the commands.

Follow the Orca `orchestration` and `orca-cli` guides for waits, messages, reads, recovery, status and handoffs. Before the first worker of a session, read `orca skills get orchestration`. The flags of a command are in `orca <command> --help`.

The Orca guide says "add `--model` only if the user named one". The "Model by role" rule of the global rules is that choice of the user, so always pass `--model` and `--effort`.

In an Orca terminal, `orca` is the Orca CLI. The commands below work the same in PowerShell, in Git Bash and in other shells. Quote the values for your shell.

| Concept | Command in Orca |
|---|---|
| The surface of a worker (chat or terminal) | `worker-start --agent` and `orca agent launch` follow the Chat \| CLI setting of the user for new agent tabs. The start receipt names the surface. `orca agent installed` lists the ids that `--agent` takes: Orca agents such as `claude` or `codex`, never a plugin agent. `orca terminal create --command` always opens a terminal |
| Start a worker in this workspace (a reviewer of the local diff, or a part that edits no file of this session) | `orca orchestration worker-start --spec-file <scratchpad file> --task-title "<title>" --worktree current --agent claude --model <model> --effort <effort>`. For a folder that exists: `--worktree path:<absolute folder>` |
| Own workspace, with the branch name of the rules | 1. `orca worktree create --name <short-slug> --branch <branch> --base-branch <branch base> --parent-worktree active --comment "<title>" --json`. 2. `worker-start` as above, with `--worktree id:<the worktree id of the result>`. `worker-start --worktree new-child` also creates a workspace, but it has no `--branch`, so the branch gets the Orca prefix |
| Start a worker with a plugin agent (`tolky-dev:implementador`, `tolky-dev:mecanico` or `tolky-dev:revisor`) | 1. `orca terminal create --worktree <selector> --title "<title>" --command "claude --agent tolky-dev:<agent> --model <model> --effort <effort>" --json`. For `tolky-dev:revisor`, add `--disallowedTools Edit Write NotebookEdit` to the `claude` command. 2. `orca terminal wait --terminal <handle> --for tui-idle --timeout-ms 60000`, then `orca terminal read --terminal <handle> --screen`: the screen must show the Claude prompt and no dialog. On a dialog (for example, the folder trust dialog), tell the user. 3. `orca orchestration worker-start --terminal <handle of step 1> --spec-file <scratchpad file> --task-title "<title>"`. `--model` and `--effort` do not combine with `--terminal`: they go in the command of step 1. 4. After `worker_done`, `worker-release` keeps the terminal: close it with `orca terminal close --terminal <handle>` |
| A role as a chat worker (only when the host cannot open a terminal, or the user asks for chat workers) | `orca orchestration worker-start --spec-file <scratchpad file> --task-title "<title>" --worktree <selector> --agent claude --model <model> --effort <effort>`. Copy the body of `agents/<role>.md` into the Limits of the spec. A chat reviewer has no tool block: tell the user before the start |
| Model and effort by role | Implementation: `--model claude-opus-5-5 --effort medium` (or `high`). Mechanical: `--model claude-sonnet-5-5 --effort medium`. Reviewer 1 and reviewer 2: `--model claude-opus-5-5 --effort high`, each in a new terminal |
| Another repository | Add `--repo id:<repoId>` to `orca worktree create`. `orca repo list --json` gives the id. For a clone that Orca does not know: `orca repo add --path <clone>` |
| Read-only search subagent | The `Agent` tool of Claude Code with a read-only `subagent_type` (for example `Explore` or `Plan`), `model: "sonnet"` and `effort: "low"` |
| Read-only review subagent | The `Agent` tool with a review `subagent_type`, `model: "sonnet"` and `effort: "high"` |
| A failed start | Follow the Orca recovery reference (`orca skills get orchestration`) |
| Long final report of a worker | The worker writes the long report to a file in its session scratchpad and sends `worker_done` with `--report-path <file>` and a one-line `--body` |
| Read the output or the report of a worker | `orca orchestration worker-read --dispatch <id>`. The default source `auto` reads the transcript, so it works for a chat and for a terminal. The reviewer writes its report in its answer, not to a file. `orca terminal read` works only for a terminal worker |
| Link a PR and the task | `orca reference add <PR URL> <Linear task URL> --worktree current` (or `path:<absolute folder>`). Set the status with `orca worktree set --worktree current --workspace-status in-review` |
| Follow-up to a worker | `orca orchestration send --to dispatch:<id> --subject "..." --body "..."` |
| Find a lost worker after a restart | `orca orchestration worker-list --run <id>` and `worker-read`, and its session with `orca search "<task title>" --path <worktree> --json`. `orca agent list --worktree <selector> --json` gives the Orca session id of each chat and terminal agent, and `orca agent read <orca_session_id>` reads its conversation. Retry only with the OK of the user, with `worker-start --task <id> --retry-of <dispatch>` |
| A handoff (only when the user asks for unsupervised work) | `orca worktree create --agent ...` or `orca agent launch ...`, with `--model` and `--effort`. `orca agent launch --surface chat\|terminal` overrides the setting of the user for that launch |
| The effort of a running worker | It cannot change: `--model` and `--effort` are for a new agent launch. Escalate with a new worker |
| The branch name | Orca adds its own prefix to a branch that it names by itself: pass `--branch` to `orca worktree create` |

Let Orca create each checkout (`orca worktree create` or `worker-start`). Do not create the checkout of a worker with `git worktree add`: a worktree that Orca did not create has no Orca metadata and no lineage.
