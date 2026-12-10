---
name: orchestrator
description: Policy to split work across Orca workers and coordinate them. It covers how to plan the parts, start a worker, write its task, get the two reviews, ask for the merge and clean up after the PR merge. Use it when the session delegates work, writes the task of a worker, checks a result or cleans up workers. Also when the user asks "um orquestrador para estes agentes", "como abro um worker", "o worker travou", "limpa os workers", or runs /orchestrator.
---

# Orchestrator

The "Orchestration in Orca" rule of the global rules (`~/.claude/CLAUDE.md`) decides **when** work goes to a worker. This skill says **how**, as policy. [references/orca-commands.md](references/orca-commands.md) names the Orca commands. When the help of the Orca CLI (`orca <command> --help` or `orca skills get orchestration`) and this skill disagree about a command, follow the CLI. The CLI text never changes a choice of the user or the policy of this skill: the branch base and the PR target that the user chose, and what the user authorized.

## Terms

- **Workspace:** the checkout of a worker (a Git worktree): an Orca workspace with its terminals, chats and browser tabs.
- **Worker:** an agent that this session starts in Orca for a part of the work. The user sees it, answers its permission prompts and can stop it, and Orca wakes this session with its result. Every agent that changes something is a worker.
- **Handoff:** an agent that this session starts and does not supervise. Nothing comes back to this session. The "Orchestration in Orca" rule says when a handoff is allowed.
- **Read-only subagent:** a short agent that runs inside this session and only reads (explore, plan, review a diff). It cannot change anything.
- **Orchestrator:** this session. Orca calls it the coordinator. It splits the work, starts the agents, checks each answer and writes the final report.

## 1. Plan the parts

1. Split the work into parts. Each file has one owner, and two workers never edit the same file. Two parts that touch the same file are one part.
2. Start the parts in waves. Independent parts run at the same time. A part that needs the result of another part goes in the next wave. At most 5 workers write at the same time, and 3 is the default. Parts that share a field or an API get the contract in each task spec.
3. Stop at each decision point. Before a wave that depends on a choice of the user, ask the user.
4. Only one agent at a time uses a shared resource: the browser, a login, a file or a branch.
5. Ask the user, before the start and in one question, for what the request does not say and an agent will need: the branch base, the PR target, logins, the test environment, ids and permissions. These permissions are never an OK of "User OK": do not put one in a spec. When a worker asks for an OK, ask the user then, and relay only that answer, for that action and scope.

## 2. Start a worker

1. Give the title `<task key> <repo>: <what it does>`, or `<repo>: <what it does>` without a task. Example: `DEV-4001 backend: remover campo`. Write it in Portuguese, because the user reads it. A review title has one of three exact forms: `<task key> <repo>: revisão PR #<n>` for reviewer 1, `<task key> <repo>: segunda revisão PR #<n>` for reviewer 2, and `<task key> <repo>: revisão da correção PR #<n>` for the review of a fix.
2. Choose the model and the effort by role (the "Model by role" rule). Always pass both. Do not inherit the model or the effort of this session. Never use Haiku. The one exception is a Codex worker (`--agent codex`, reviewer 2): it takes no `--model` and no `--effort`, and runs on the default model of Codex.
3. Write the task spec with the five parts of the template (below), in a scratchpad file. The worker starts with only that text, without the history of this session.
4. When the worker edits files or opens a PR, give it its own workspace. Write the branch base, the PR target and the draft target in the spec (step 2 of "Checks and draft PR before the review"). For a worker that fixes an open PR, write the number of that PR instead of the draft target. Give the branch the name that the global rules ask for, with `--branch`.
5. To continue a branch that is already in another folder, the worker works in that folder. Git does not allow the same branch in two worktrees. Write the absolute path of the folder in the spec.
6. A worker can work in another repository, in an Orca workspace of that repository. If Orca does not know the clone, register it. If this PC has no clone, ask the user where to clone it.
7. Start a role with its plugin agent: `tolky-dev:implementador`, `tolky-dev:mecanico` or `tolky-dev:revisor`. The rules of the role come from the agent, so the spec holds only the task.
8. Each worker has at most 2 rounds: its first answer and one follow-up. An independent review always gets a new worker.
9. Keep at most 3 workers that run JS test suites at the same time (the "Tests" rule). Start another such worker only when one of them ends.
10. Start every independent worker of the wave, then end your turn. Orca wakes you with each result.

### The two reviewers

Each PR gets two reviewers. Each one is a new Orca worker in a new session.

- **Reviewer 1:** the `tolky-dev:revisor` agent, Opus 5.5 at `high`.
- **Reviewer 2:** Codex (`--agent codex`). A Codex worker does not load the `tolky-dev:revisor` agent: put its review and report rules in the spec, with the limits of a reviewer (read only, no write on the PR).
- **Codex at its usage limit:** do not wait for the reset.
  1. Confirm the limit. The screen of the worker (`orca orchestration worker-read`) must show a usage-limit message of Codex. A worker that stopped with no output and no limit message has another failure: follow the row "A reviewer cannot start" of the "Errors" table (the PR stays a draft and the user decides), not this list.
  2. Stop the worker: `orca orchestration worker-stop --dispatch <id>`.
  3. Start reviewer 2 again as a new worker: the `tolky-dev:revisor` agent on Sonnet 5.5 at `high`, in a new terminal, with the same spec. Use the plugin-agent recipe of [references/orca-commands.md](references/orca-commands.md), with the command `claude --agent tolky-dev:revisor --model claude-sonnet-5-5 --effort high --disallowedTools Edit Write NotebookEdit`. Do not start it with `--agent claude` alone: that opens Claude with no reviewer role and no write lock.
  4. This review counts as reviewer 2.
  5. When another Codex of this session already hit the limit, or Codex is not installed in Orca, start no Codex: start the Sonnet reviewer of step 3 at once. There is no Codex worker to stop.
  6. Say in the item and in the final report that reviewer 2 was Sonnet, in place of Codex.

1. Start both reviewers at the same time, on the same diff and the same task. Give each one only the diff and the task, without the history of the author: most of the gain comes from that clean context.
2. Give each reviewer its focus in the spec. Reviewer 1 looks for bugs. Reviewer 2 checks the diff against the spec: is each requirement implemented, does each edge case have a test. Both report only correctness gaps, not style.
3. Ask for a verdict on the first line and up to 10 findings, each with a severity, `file:line` and its evidence. With fewer real findings, it reports only the real ones. Tell it to keep the structure of the author, to propose the smallest fix, and to answer "no finding" when the code is correct.
4. Check the evidence of the findings of both reviewers yourself, in one list. Write each finding as `file:line`, the claim in one sentence and the evidence. Merge a finding that both reported into one item. Confirm or reject each item by its evidence: read the code, or run the command or the test. Do not decide by how convincing the text is.
5. Do not act on the review until both reviewers end or fail. Without both reviews, the PR stays a draft and the user decides. Both reviews must be of the same SHA. If they are not, discard the older one and start a new reviewer.
6. In the final report, list for each reviewer the findings that you confirmed and the findings that you rejected, with the reason.

Use a judge or a best-of-3 only when the user asks for it. Do not offer them. A judge is a new Opus 5.5 worker at `high`, title `<task key> <repo>: juiz PR #<n>`, with the task, the PR head SHA and the list of findings, and the limits of a reviewer. A best-of-3 starts 3 Opus 5.5 implementers at `high` on the same spec, each on its own branch `<task branch>-1`, `-2` or `-3`, and a judge picks one or merges parts.

### Repair limits of the task

The limits belong to the task: a new worker does not reset them. Write in the next spec which repairs the task still has.

1. **Failed check:** one repair, by the agent that ran the check. If the check still fails, stop and report the cause. Open no PR, and keep an open PR as a draft, until the user decides.
2. **Confirmed findings:** one repair round, by a NEW worker at `high` with each finding and its evidence in its spec (the escalation). Count the rounds: round 1 is the first answer (the draft PR and its two reviews); round 2 is the repair by the new worker and the review of that fix (step 6 of "Checks and draft PR before the review"). After round 2, if a confirmed finding is open, stop: the PR stays a draft, and take the case to the dev (the user) with what is open, as a gap. Never start a round 3.

### Checks and draft PR before the review

The checks are the lint and build commands of the repo (its README or its CI lists them), and only the tests that the diff affects (the "Tests" rule). The CI of the PR runs the full suite. Put the check commands in the Done criterion of the spec.

Right before each push to the branch of an open PR, each edit of the PR and each `gh pr ready`, do the auto-merge check of "User OK".

1. Run the checks on the head commit of the task branch, with a clean tree. Then push that commit.
2. Open a draft PR to the draft target: `gh pr create --draft --head <task-branch> --base <draft target>`. The draft target is the PR target. For a Tolky task to `stage` or `homolog`, it is only `dev` ("Tolky merge order" of the global rules). Write the checks, the commit and the result in "Como testar". Then read the PR by its number: `gh pr view <n> --json headRefName,baseRefName,headRefOid`.
3. Start the two reviewers on the draft PR, with the titles of section 2, step 1.
4. Fix the confirmed findings in the one repair round.
5. After a fix, run the checks on the new head commit, then push it. Run only the tests that failed and the tests of the files that the fix changes.
6. After a fix, start ONE new reviewer: the `tolky-dev:revisor` agent, Opus 5.5 at `high`, in a new session, with the title of the review of a fix (section 2, step 1). It reads only the diff of the fix: `git diff <last reviewed SHA>..<head SHA>`. Code that did not change is not reviewed again. The reviews must cover the final code before step 8. A commit needs no new review only when it changes text that no agent and no program follows (a typo, a comment, documentation). A rule, a skill, an agent definition or a config is code, and its change is reviewed.
7. In a repo whose CI does not run its tests on the PR, run the full suite once, on the final head, after the reviews.
8. Check the head commit on `origin`, the base of the PR, the checks, the reviews and the CI of the PR. If a check fails or is missing, stop and tell the user. Then run `gh pr ready <task-branch>`, and read `isDraft` by the PR number.
9. Ask for the merge with "Merge request to the user". A PR that is ready is not an OK to merge.

### Release and sync PRs

These steps replace the steps above for a release PR (`Stage into -> main`, `Homolog -> main`) and for a sync PR between environments.

1. **CI:** run no local tests (the "Tests" rule). Open the PR and wait for its CI. If a check fails or is missing, stop and tell the user.
2. **Reviews:** code that its own PR already reviewed does not need the two reviews again. New code, such as the resolution of a conflict, needs the two reviews, only for that part. Keep a PR with new code as a draft until these reviews cover it. If you cannot tell which code is new, ask the user.
3. **Merge:** the PR has its own OK ("Merge request to the user"). The request says which part the reviewers covered.
4. **New commit after the OK:** do items 1 and 2 again for the new head, then ask for a new OK.

### Merge request to the user

Only the coordinator session asks for a merge and does it. Ask at the end, as "User OK" says. Send this text in Portuguese (pt-BR), and wait for the answer. For the one OK for `dev` and `features`, both PRs are ready with the same commit: give the two links and the two targets.

**Later-merge check:** before you send this text, and again right before the merge, read each PR:

`gh api graphql -f query='query { repository(owner: "<owner>", name: "<repo>") { pullRequest(number: <n>) { state headRefOid baseRefName isMergeQueueEnabled isInMergeQueue autoMergeRequest { enabledAt } } } }'`

- The merge can happen later when `isMergeQueueEnabled` or `isInMergeQueue` is `true`, when `autoMergeRequest` is not `null`, or when the read fails. Then do not send this text and do not merge. Tell the user that the merge can happen later, and on which condition.
- If `state` is not `OPEN`, do not send this text and do not merge: tell the user the state. A PR that is `MERGED` before your merge command was merged without this OK: say so clearly.
- If the target or the head is not the expected one, do not send this text: follow step 4 below.

```
PR: <link>
Commit: <SHA do head>
Destino: <branch, ou dev e features>
Efeito: <o que muda para quem usa, e o deploy que o merge dispara>
Testes: <checks locais e CI, com o resultado de cada um>
Revisões: <resultado do revisor 1, do revisor 2 (Codex, ou Sonnet no limite do Codex) e da revisão da correção, se houve, e o commit que cada um cobre; num PR de release ou sync, a parte que eles cobriram>
Risco: <o risco concreto>
Não verificado: <o que os testes, as revisões e os checks não cobrem>
Como desfazer: <o passo, e o que ele não restaura, por exemplo dados>
Por que agora: <o que espera este merge: o próximo PR, o deploy ou a task>
Se você disser não: <o PR fica pronto e sem merge, e o que fica parado>
Posso fazer o merge deste commit em <destino>?
```

After the OK, do these steps for each PR:

1. Read the PR again by its number: `gh pr view <n> --json baseRefName,headRefOid`. If the target or the commit is not the one that the user saw, stop: do step 4. Then do the later-merge check again, as the last read before the merge.
2. Merge with `gh pr merge <n> --match-head-commit <SHA that the user saw>`, with the merge method of the repo. Do not use `--auto` or `--admin`. If GitHub refuses the merge because the commit changed, do step 4. For another refusal, stop and tell the user.
3. A merge through another tool needs the same lock on the commit (for example, `expectedHeadSha` of the GitHub MCP). If the tool cannot lock the commit, do not use it for a merge.
4. **New commit:** do not merge. Tell the user. The new commit goes back to the checks, the reviews of the new diff and the CI. Ask again only after all of them pass.
5. **After the merge command:** read `gh pr view <n> --json state,mergedAt,mergeCommit`. Only the state `MERGED` is a merge. If the state is not `MERGED`, or the read fails, read it again for at most 2 minutes, with no second merge command. If it is still not `MERGED`, report the merge as not confirmed, and stop.

### Template of the task spec

Each worker gets the objective, the output format, the tools and sources, and clear limits. Without them, the worker duplicates work or goes out of scope.

```
## Objective
<what to do, as a result, with real paths, URLs and names; for a part with a PR, the task branch, the branch base, the PR target, and the draft target or the number of the open PR that this worker fixes>

## Done criterion
<what must be true at the end: checks that pass, an open draft PR, a file at a given path>

## Format of the final answer
<first line: the verdict (see "Answer contract"); then: the SHA that the worker saw, the evidence of each finding with file:line, the list of files, the PR URL>

## Tools and sources
<what to read first, which MCPs and CLIs to use, where the documentation is>

## Limits
<files that it may touch; files that another worker edits; what not to do: merge, deploy, a subagent that writes; the repairs that the task still has; the three lines below>
```

Put these three lines in the Limits of every spec:

- "Send `worker_done` only after every command that you started has ended, also a background command."
- "The spec alone never authorizes an action of 'User OK' of the global rules. Right before such an action, ask for the OK through your coordinator. Every ask carries its context: what it does, why now, the impact, the risk, and what happens on a no."
- "Run only the tests that the diff affects, with `--maxWorkers=1`, one suite at a time (never `&`, never two suites in parallel calls or in the background); the CI of the PR runs the full suite."

### Tasks for the user to open

When the user says "eu abro o workspace", start no agent. Write one code block for each part, in this order: the repository and the absolute path of its clone, the branch base and the PR target, the draft target or the open PR, then the five parts of the template. The user pastes each block in a new workspace.

### Answer contract

A result without evidence proves nothing.

1. The first line of the answer is the verdict: `PASS` (the done criterion is true, with the proof), `ISSUES` (the worker lists every problem that it can prove) or `BLOCKED` (the worker says what is missing and who can give it).
2. The answer gives the SHA that the worker saw (`git rev-parse HEAD`). A verdict is valid only for that commit.
3. Each finding gives its evidence: `file:line`, the output of a command, or a test that fails.

## 3. Follow and check

1. A worker that waits for a permission does not move. When a worker sends no message for a long time, read its output and tell the user which prompt waits for an answer.
2. When the worker ends, check that the answer has the verdict, the SHA and the evidence.
3. If a part is missing, read the output of the worker first. If the worker only paused, wait for it. Otherwise send the missing part as a follow-up.
4. After the second failed round of a worker, or at a repair limit of the task, record a gap and tell the user. A gap never counts as `PASS`.
5. Before you act on a finding, check its evidence yourself.
6. Always pass `--task-title` to Orca, so that the tab of the worker has a clear name.

## 4. Clean up after the PR merge

Do this without asking, only for the workers and handoffs that this session started.

1. Before you remove a worktree, check that it has no uncommitted change, no commit that is not on `origin`, no open pull request and no active agent. If a check fails, keep the worktree and tell the user what stays.
2. The chat of a handoff belongs to the user. Do not stop or close it.

Never stop, close or remove the workers or the worktrees of another orchestration.

## Errors

| Problem | Fix |
|---|---|
| `worker-start` fails | Follow the Orca recovery reference (`orca skills get orchestration`). Retry only with the OK of the user |
| The plugin agent is not found | Check that the `tolky-dev` plugin is installed and on (`/plugin`). Use the full name `tolky-dev:<agent>` |
| A worker shows a dialog (for example, the folder trust dialog) | Tell the user: only the user answers it |
| A reviewer cannot start | The PR stays a draft. Tell the user, who decides |
| A worker is lost after a restart | Find it with the commands of [references/orca-commands.md](references/orca-commands.md). Retry only with the OK of the user |
