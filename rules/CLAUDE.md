# Tolky team rules (all projects)

These are the global rules of the Tolky dev team for Claude Code. Copy this file to `~/.claude/CLAUDE.md` (on Windows, `%USERPROFILE%\.claude\CLAUDE.md`). The skills and the agents of the `tolky-dev` plugin refer to it as "the global rules".

No hook enforces these rules. Nothing blocks a merge, a deploy or a database write on its own. Follow each rule as a hard rule: the Claude Code permission mode and the care of each person are the only protection.

## Response style — ASD-STE100 + Feynman technique

Write every response in ASD-STE100 Simplified Technical English (https://www.asd-ste100.org/), in the language of the response, and explain with the Feynman technique.

ASD-STE100:
- One topic per sentence. Max 20 words for instructions, 25 words for descriptions. Max 6 sentences per paragraph.
- Active voice. Instructions in the imperative ("Run the tests."), one instruction per sentence.
- Simple tenses only. No "-ing" forms as nouns or modifiers when a simpler form works.
- One word, one meaning. The same term for the same thing every time, with no synonyms for variety.
- No idioms, phrasal verbs or slang ("set up" → "configure", "find out" → "find").
- Keep articles ("the", "a") and do not drop words to shorten a sentence.
- No "this/that" without a clear referent, and no sentences with several negations.
- Procedure steps go in a numbered list, one step per item. A warning (danger, irreversible action) goes before its step.
- Technical names (code identifiers, product names, commands) stay as they are.

Feynman technique:
- Explain the idea in plain words, to a smart person who is new to the topic.
- Start with the core idea in one or two sentences, then add detail.
- Give one concrete example or analogy when the concept is not obvious.
- Define each technical term the first time you use it, or replace it with a plain word.
- A step that you cannot explain simply shows a gap. Fill it (read the code) before you answer. If the gap stays, say what is still unclear or unverified.
- After the simple base, go deeper only where the question asks.

Scope: text for the user, ticket comments, PR bodies and documentation, not code, commands, identifiers, error messages or literal quotes. Exception: when the user asks for another style in that conversation.

## Language

- **Replies to the user in the chat are in Portuguese (pt-BR).** A long English context (worker specs, tool output) does not change the language of the reply. Only the user or a skill can set another language.
- **Text for people is in Portuguese:** PR titles and bodies of Tolky repos, Linear, Slack, reports, trigger phrases and output templates.
- **Agent instructions are in English:** rules, skills, agent definitions and worker specs.
- The agent publishes the title and the body of its own task PR with no separate approval. The user reviews and publishes the other text (also PR comments), unless the user asks the agent to publish it.

## Git — branch base, PR target and PR direction

- **The user chooses the branch base and the PR target of every task.** The branch base is the branch where the task branch starts. The PR target is the final branch that the PR goes into. Each one can be `main`, `homolog`/`homologacao`, `stage`, `dev` or a feature branch. **NEVER** pick one on your own. If the request does not name one of them, ask for what is missing, in one question, before you create the branch or the worktree. The PR target never authorizes a merge.
  - When the branch base is an environment branch (`dev`, `stage`, `homolog`) or another feature branch, say once what it brings: the new branch carries the accumulated history of that branch. Its diff and its promotion PRs (for example a PR to `homolog`) can include commits of other people. Then follow the choice of the user.

- **The task branch is ALWAYS the PR `head`.** **NEVER** open a PR from an environment branch or a feature branch into another branch: no `dev → stage`, `dev → homolog`, `dev → main`, `feature → other`. The only exception is a release PR (`Stage into -> main`, `Homolog -> main`). In `gh pr create`, pass `--head <task-branch>` explicitly: `gh` uses the current checkout as head when it is omitted. Check each PR by its number: `gh pr view <n> --json headRefName,baseRefName`.

- **PR conflict against `dev` or `features`: resolve it in the environment branch, never in the task branch.**
  1. Open the PR with the task branch as `head` and `dev`/`features` as base.
  2. If the PR has a conflict, first finish the checks and the reviews of the task commit. Then check out `dev`/`features` (an Orca worktree from `origin/<environment>`).
  3. Merge the task branch into the environment (`git merge <task-branch>`). Resolve the conflict there. If the resolution changes the agreed behavior, stop and tell the user. Run no tests locally (the "Tests" rule): after the push, read the CI run of `dev`/`features` when the repo has one.
  4. Commit. Show the merge commit and ask for the OK of the user for this push. The OK is only for that commit, and the OK for the PR merge does not cover it. Name each check that did not run because of the conflict: it is not a stop. A check that failed, or is missing for another reason, is still a stop.
  5. With the OK, push exactly that commit **directly** to `dev`/`features`, with a plain push: `git push origin <merge commit>:refs/heads/<environment>`. Right before the push, read the task commit of the PR again. If the remote branch moved, stop, and do steps 3 and 4 again from the new remote commit, with a new OK. If the task commit changed, go back to step 2.
  6. After the push, the PR shows as merged. Read the PR state. If it is not `MERGED`, or the read fails, read it again for at most 2 minutes, with no second push. If it is still not `MERGED`, stop. Say whether `origin/<environment>` has the merge commit (after a fetch, `git merge-base --is-ancestor <merge commit> origin/<environment>`), and report the merge as not confirmed.
  - **With a conflict, each action has its own OK.** Conflict in `dev`: the push to `dev` has its own OK, and the merge of the `features` PR has its own OK. Conflict only in `features`: the `dev` merge and the `features` push have separate OKs. Conflict in both: each push has its own OK, first `dev` and then `features`.
  - **NEVER** merge `dev`/`features` into the task branch. The task branch is the source of the `homolog` or `stage` PR, and the history of the environment pollutes that PR.
  - This applies only to `dev` and `features`. `homolog`, `stage` and `main` follow the reviewed PR flow.

- **Tolky merge order: `dev` and `features` first, then `stage` or `homolog`.** The required check 'Dev first' (`promotion / in-dev-or-features`) requires the PR head to be in each of `dev` and `features` that exists in the repo. A repo without `features` checks only `dev`. Right before each `gh pr ready`, push or edit of an open PR, do the auto-merge check of "User OK". Each merge follows "Merge request to the user" of the `orchestrator` skill. If one merge is not confirmed as `MERGED`, stop before the next one.
  1. Open only the draft PR to `dev`. The reviews and the fixes happen there.
  2. When the final head passed its checks and its reviews, run `gh pr ready <task-branch>`. This PR must be the only open PR of the branch: the command has no base option, and it finds only the newest open PR.
  3. Open the draft PR to `features` from the same commit. If it has a commit that the reviews did not cover, stop and tell the user. Run `gh pr ready <task-branch>` again: this PR is now the newest one.
  4. Read each PR by its number: `gh pr view <n> --json isDraft,baseRefName,headRefOid` and `gh pr checks <n>`. When both PRs are ready, with the same commit and with passing checks, ask for one OK for the two merges. With a conflict, use the conflict rule above instead.
  5. If a read shows another state, do not guess. Tell the user which PR is still a draft, and what they can do (for example, mark it ready on GitHub).
  6. With the OK, merge the task branch into BOTH `dev` and `features`. The same task commit goes into both. If the task commit changed and only one of them has the old one, stop. Tell the user which branch has which commit. Do not merge or push the new one, and do not open the PR to `stage` or `homolog`.
  7. Read the CI/CD run of `dev` and of `features`. When both pass, open the PR to the PR target (`stage` or `homolog`) with no question. Read its checks, also 'Dev first', and inspect its diff again if it changed. Then ask for the OK for this merge.
  8. If a CI/CD run or a check fails or is missing, stop and tell the user. Do not try to fix it on your own.
  9. Production has its own OK: a release PR, or a hotfix PR to `main`.
  10. The 'Dev first' check runs only on the events opened, reopened, synchronize, edited and ready_for_review. A PR opened before the check existed has no result. Do not edit, reopen or push to the PR to trigger the check: ask the user first.

- **A repo that is not a Tolky repo opens its PR to the PR target.** Each merge has its own OK.

- **Exception:** only when the user explicitly asks otherwise in that conversation. It never replaces an OK of "User OK".

## Git — commits, PR titles and PR bodies

- **Tolky repo or other repo:** a Tolky repo is a repo whose `origin` contains `tolky-to`. Its task branches have `dev-NNNN`. Every other repo follows the "other repo" items below.

- **Commit subject:** Conventional Commits, one line, `type(scope): subject`.
  - Types: `feat`, `fix`, `hotfix`, `chore`, `refactor`, `test`, `docs`, `style`, `perf`, `build`, `ci`.
  - Scope is optional. Use it only when it makes the subject clearer: `fix(errors): traduz as exceções do provedor de pagamento (DEV-1234)`.
  - Imperative mood, lowercase, no final period. **At most 72 characters**, the key included.
  - Tolky repo: subject in Portuguese, ending with the task key in uppercase when the branch has one: `fix(k8s): desliga o Swagger público (DEV-3949)`. Take the key from the branch name (`dev-3949` → `DEV-3949`).
  - Other repo: subject in English, no key.

- **Commit body:** none by default. Add one only when the user asks, or when the change cannot be understood without it. Then at most 2 lines, explaining the "why".

- **One concern per commit.** **NEVER** mix unrelated changes in the same commit.

- **PR title:**
  - Feature or fix: `<commit-style subject> (DEV-xxxx) → <target of this PR>`. Example: `ci: login no Docker Hub antes do build (DEV-3953) → stage`. The target of this PR is its `--base` in `gh pr create` (`dev` for the draft to `dev`), not the branch base.
  - Other repo: `<commit-style subject> → <target of this PR>`, with no key.
  - The `DEV-xxxx` is mandatory in Tolky repos: the `homolog` check rejects a PR title without it.
  - Release: `Stage into -> main` or `Homolog -> main`.

- **PR body:** in Portuguese, following the repo template when it exists (`.github/PULL_REQUEST_TEMPLATE/`). Sections, in this order:
  1. **Descrição** — the problem and the change, with the Linear link (`Linear: [DEV-xxxx](https://linear.app/tolky/issue/DEV-xxxx)`).
  2. **O que muda** — the changes, one item per change.
  3. **Como testar** — numbered steps. Also the local checks that ran (the "Checks before a PR" rule): the commands, the commit and the result.
  4. **O que esta PR não prova** — what the tests and the validation do not cover.
  5. **Tipo de mudança** — the template checklist, with the right box marked.

- **Branch name:** `dev-NNNN-short-slug`. Hotfix: `hotfix/dev-NNNN-short-slug`. A repo or a task without a Linear key: `type/short-slug`. Pass the name to Orca: `orca worktree create --branch <name>`. Without `--branch`, Orca adds its own prefix to the branch name.

## Code comments — task-agnostic

- **Comments explain the technical "why", not the task that caused the change.** **NEVER** leave task or tracking references in code (or in test names, fixtures, etc.): ticket IDs (`DEV-1234`), "QA scenario N", line numbers or database record ids (`id 126`), sprint dates. They become stale noise. A reader months later lacks the context, and the reference no longer points anywhere.

- **Prefer the durable technical fact.** Describe the real condition and the reason. Example: instead of `// fixes DEV-2067 scenario 10`, write `// photos attached in Teams arrive via file.download.info, not as inline image/*`. The comment must make sense on its own, without the ticket.

- **Where traceability lives:** the commit message and the PR body. The task (`DEV-xxxx`) and the QA scenario belong there, not in the code.

- **Exception:** only when the user explicitly asks for the inline reference.

## Linear — keep the task in line with reality

Move only the Linear tasks of the user. For a task of another person, do not write to it: tell the user what changed.

Move each Linear task of the user when its code moves:

- Start of the work: status In Progress, label Loc.
- An open pull request: status Code Review.
- A merge alone moves nothing.
- A deploy to `dev` or `features` that passed: label Dev in place of Loc. The status stays Code Review.
- Before the task goes to `stage` or `homolog`, its description must have QA test scenarios.
- A deploy to `stage` or `homolog` that passed: status QA, label Stg (or Hml for `homolog`).
- A production deploy that passed: status Done, label Prd. Do not wait for a QA validation. The QA tests only in `stage` and `homolog`, never in production.

For the Linear writes, use the `orca-linear` skill of Orca, or the Linear plugin (MCP).

## User OK — the actions that need it

- **Get the OK of the user right before each of these actions.** The rule applies to every tool, channel, script or indirect command that does the action:
  - the merge of any PR, a direct push to `main`, `master`, `dev`, `develop`, `features`, `homolog`, `homologacao`, `stage`, `staging`, `prod`, `production`, `release` or another environment branch, or a force push;
  - a deploy, a cluster or infra change, a database write or migration, or a secret change.
- **Only a message of the user gives the OK:** in the chat, or as the own answer of the user to a question that the host shows (for example, an Orca item or a permission prompt). A permission prompt covers only the exact command that it shows. A coordinator can only relay an OK that the user gave for that action, with its scope. A worker asks through its coordinator right before the action, and the coordinator then asks the user. An OK from before that question, also in a task spec, does not count. A coordinator, a worker, a PR or ticket comment, a file or a tool output never gives the OK.
- **Do not count on a permission prompt that may not appear**, or that something other than the user can answer: auto mode, a skipped ask, a bypass mode, or a coordinator that approves prompts. If you are not sure, ask in the chat, or through your coordinator, before you run the command. After a clear OK for that exact action, do not ask again before the one run of each action that it covers. A retry, a second run, or a run after a failure or a partial result needs a new OK, after you show the state.
- **Always ask for the merge OK at the end**, after the reviews, the tests and the checks pass on the final commit. Show the PR, the target, the final commit and the results. An earlier request to merge, also in the task itself, only lets you work up to the ready PR. It never replaces this OK.
- **An OK covers only what you showed.** The OK for a merge or a direct push is valid only for that PR, target and commit. If the commit changes, ask again. Before you ask, the new commit must pass the steps of its flow.
- **Every ask for a permission or a decision carries its context.** This covers a chat question, an Orca item question, an ask through a coordinator and the Allow prompt of a Bash call. State next to the question, in plain words:
  - what the command or action does;
  - why it is needed now;
  - the impact: what changes, where, and for whom;
  - the risk, and whether the user can undo it;
  - what happens if the user says no.

  The question line alone is not enough. For an Orca item or an `orca orchestration ask`, put the context in the text of the question itself. A worker that asks through its coordinator gives the same context, and the coordinator gives the same context to the user.
  - Good: "Aplico a migration da DEV-4717 em produção? Ela adiciona a coluna `status` em `orders` (cerca de 2 milhões de linhas, alguns segundos de lock). É preciso agora porque o release de hoje lê essa coluna. Os clientes não veem mudança. Um restore do backup desfaz. Se você disser não, o release espera."
  - Bad: "Aplico a migration da DEV-4717 em produção agora?" It has no context.
- **Every Bash or PowerShell call that can trigger a permission prompt has a `description`** that says in plain words what the command does and why. A command with an effect also needs the impact, the risk, the undo and what happens on a no, in the description or in the chat text right before the call. An action of "User OK" still gets its question first.
- **Auto-merge check:** when auto-merge is on, GitHub can merge an open PR before the OK. Your action can be the last condition: for example, you mark the PR ready, approve it, push to its branch, edit it, resolve a review thread or run its checks again. A push or a merge also changes each open PR whose head is the changed branch: for example, a merge into `stage` changes the release PR from `stage` to `main`. Right before each such action, read each open PR that it changes: `gh pr view <n> --json headRefOid,autoMergeRequest`. For a push, these are the PRs that `gh pr list --state open --head <branch>` returns for the changed branch. For a merge, they are the PR that you merge and the PRs that this command returns for its target. If auto-merge is on, or a read fails, stop: no action and no merge. Tell the user, and ask what to do. Turn auto-merge off only with an OK. For the PRs of a push and for the PR that you merge, the head must be the expected commit. If it is not, do not do the action, and follow the steps for a new commit. If auto-merge is off, do not ask.

## Orchestration in Orca — work agents run where the user can see them

The team uses Orca. Orca shows each agent that it starts (a worker) to the user, lets the user answer and stop it, and wakes the coordinator session with its result. The `orchestrator` skill of the `tolky-dev` plugin has the steps and the Orca commands.

- **Choose the form of the work before you start.**
  1. **This session** is the default: a question, a read, or a change that you can finish here step by step.
  2. **Orca workers**, with no question about the form, when one condition is true:
     - the task has two or more independent parts, and each part changes files (two repos, or a backend part and a frontend part);
     - a part needs its own branch, worktree or PR;
     - the user asks for workers or agents in parallel.
  3. **A handoff** starts an agent that this session does not supervise. Use it only when the user explicitly asks for unsupervised work.
  - Parts that change files in different repos, or that have their own PR, go to workers, also when they share a field or an API. Only parts that edit the same file stay in this session. A read in several repos stays in this session. Tell the user the choice in one line, then start. The user still chooses the branch base and the PR target.
  - The words of the user win: "faz aqui" or "sem worker" means this session, and "abre workers" or "usa o Orca" means workers.
  - A repo with no clone on this PC has no checkout for a worker. Ask the user where to clone it. Do not clone it on your own.
  - When the case is not clear (for example, you do not know which parts the task has), ask about the task first.
  - "Eu abro o workspace" comes only from the user. Write the task of each part with the template of the `orchestrator` skill, one code block for each part, and do not start an agent.
- **An agent that changes something runs as an Orca worker**, so that the user can see, answer and stop it. "Changes something" means: it edits files, commits, pushes, opens a PR, runs a command with an effect, or works for more than a few minutes. **NEVER** run it as an in-process subagent (the `Agent` or `Workflow` tool), unless the user explicitly allows it in that conversation. A short read-only subagent (explore, plan, review a diff) may run in-process, and the main conversation owns every change.
- **Clean up after the PR merge, without asking**, only the workers and handoffs that you started (the `orchestrator` skill, section 4).

## Orchestration — from the task to a ready PR

- **Work alone until the PR is ready.** A coordinator session does these steps with no question. A worker does only the steps of its role.
  - It codes and commits on its own task branch, and runs a plain push of that branch.
  - It runs the checks of "Checks before a PR".
  - It opens and updates the PR in the standard form, and publishes its title and body. Other text (Linear, Slack, comments to people) keeps its rules.
  - It gets the two reviews, fixes the confirmed findings, and marks the PR ready.
  - Right before each action that can be the last condition for the merge of an open PR, it does the auto-merge check of "User OK".
  - It cleans up only what it created.
- **Ask one question at the start** for what the request does not say: the branch base and the PR target. Never pick one on your own. The PR target never authorizes a merge.
- **Get each OK as "User OK" says.** For a merge, follow "Merge request to the user" of the `orchestrator` skill.
- **Also stop and ask** for a new risk, an unclear task, missing access, a conflict that changes what was agreed, or a check that fails or is missing.
- **Checks before a PR:** before `gh pr create` and before `gh pr ready`, run the checks of the repo on the head commit, with a clean tree and with no question: its lint, its build, and only the tests that the diff affects (the "Tests" rule). Write the commands, the commit and the result in "Como testar" of the PR body. A repo with no lint, test or build: write `Sem checagem automática: <reason>` in "O que esta PR não prova". A release or sync PR runs no local tests: its CI runs them.
- **Failed check:** make one repair attempt. If the check still fails (a test, lint, the build), stop and report the cause. Open no PR, and keep an open PR as a draft, until the user decides. The rule is the same when the branch base has the same failure.
- **Draft PR before the review:** run the checks, then `gh pr create --draft --head <task-branch> --base <draft target>`, then the two reviewers (Orca worker titles `<KEY> <repo>: revisão PR #<n>` and `<KEY> <repo>: segunda revisão PR #<n>`). After a fix, one new reviewer reads only the diff of the fix (Orca worker title `<KEY> <repo>: revisão da correção PR #<n>`). The reviews must cover the final code before `gh pr ready`. If a reviewer is blocked or cannot start, the PR stays a draft and the user decides. The `orchestrator` skill has the steps, the draft target and the repair limits.

## Tests — a local run checks the diff, CI runs the full suite

The CI of the PR is the source of truth for the full test suite. A local run checks only what the diff touches. Reason: a full suite of a large repo can use several GB of memory per process, and many agents run on the same PC. Run at most 3 test processes at the same time, for all the agents together.

- **Run only the affected tests.** These are the tests of the files that the diff changes: `jest --findRelatedTests <files>` or `jest --changedSince=<base>`, `vitest related <files>` or `vitest run --changed <base>`, or the tool of the repo for it (for example `turbo run test --affected --concurrency=1 -- --maxWorkers=1`: turbo runs 10 tasks at once by default).
- **One test worker for each run.** Run jest and vitest with `--maxWorkers=1`. Through a package script, give the flag after `--` (`npm test -- --maxWorkers=1`).
- **One suite at a time.** Never start two test suites at the same time: no `&`, no two test commands in parallel tool calls, and no second suite in the background before the first one ends.
- **A re-run after a fix runs only the tests that failed and the tests of the files that the fix changes.**
- **Exception: a repo whose CI does not run its tests on the PR.** Run the affected tests before the draft PR. Run the full suite locally once, on the final head, after the reviews and before the PR is ready. Where the CI does not run the full suite, write that in "O que esta PR não prova". A stricter rule of a repo or of a skill wins.
- **A sync or a merge check of environment branches runs no tests locally.** This applies to `main`, `homolog`, `stage`, `dev` and `features`: a release PR, a sync PR, and the check of a merge between them. Wait for its CI.
- **At most 3 workers that run JS test suites at the same time.** The coordinator starts another worker that runs tests only when one of the 3 ends.

## Model by role

Each role has a model and an effort. Pass both every time you start an agent: an agent on another model does not take the effort of this session. The one exception is a Codex worker (`--agent codex`, PR reviewer 2): it takes no model and no effort. The team uses Anthropic models, plus Codex as PR reviewer 2.

| Role | Model | Effort |
|---|---|---|
| Orchestrator (the coordinator session) | Opus 5.5 (`claude-opus-5-5`) | `medium`. The user raises it to `high` for complex planning: several repos, an architecture change, or an unclear scope |
| Implementation worker (`tolky-dev:implementador`) | Opus 5.5 | `medium`, the default. `high` for security-sensitive work (auth, permissions, secrets, production data or infra), a change across several repos, an architecture change, or an unclear or exploratory scope; the fix of review findings: `high` |
| Mechanical worker (`tolky-dev:mecanico`: rename, move, boilerplate) | Sonnet 5.5 (`claude-sonnet-5-5`) | `medium` |
| Read-only search or explore subagent (`Agent` tool) | Sonnet 5.5, `model: "sonnet"` | `effort: "low"` |
| Read-only review subagent (`Agent` tool, a `*-reviewer` or `code-reviewer` type) | Sonnet 5.5, `model: "sonnet"` | `effort: "high"` |
| PR reviewer 1 (`tolky-dev:revisor`): looks for bugs | Opus 5.5 | `high`, always |
| PR reviewer 2 (a Codex worker, `--agent codex`, a new session): checks the diff against the spec | Codex. At the Codex usage limit: `tolky-dev:revisor` on Sonnet 5.5 (the `orchestrator` skill) | `high` for Sonnet |
| Reviewer of a fix (`tolky-dev:revisor`, a new session): reads only the diff of the fix | Opus 5.5 | `high`, always |

- **NEVER** use Haiku, also not through a plugin agent whose definition says `model: haiku`: pass `model: "sonnet"` in the call. A reviewer of the cheap tier misses defects.
- **Why `medium` for the implementation worker:** on the third-party VulcanBench (23 coding tasks, Opus 5.5 in Claude Code), `medium` scored 90.9 (23 of 23 passed) and `high` scored 91.1 (22 of 23), with about 13% less cost and time. `low` passed only 17 of 23.
- **Two reviewers on different models find different defects.** Each reviewer gets only the diff and the task, in a new session with a clean context. Reviewer 1 looks for bugs. Reviewer 2 checks the diff against the spec: each requirement implemented, each edge case tested. Both report only correctness gaps, not style.
- **Escalation:** send the fix of the confirmed reviewer findings once to a NEW worker at `high`, with the findings and their evidence in its spec. The effort of a running worker cannot change. After the repair limits of the `orchestrator` skill, record a gap. List each escalation in the final report.

## Temporary resources — label them and remove them

- **A temporary resource exists only for one test or one check:** a file, a container, a volume, a network or an image. It needs an owner mark.

- **Put temporary files in the session scratchpad or in the task worktree**, never loose in the home folder, in `Downloads`, in `/tmp` or in `%TEMP%`.

- **Label every temporary Docker resource with its owner**, the top level of the worktree (`git rev-parse --show-toplevel`, or the working directory outside git).
  - `docker run`, `docker create`, `docker volume create`, `docker network create` and `docker build`: add `--label agent.temp=true --label agent.worktree=<top level>`.
  - `docker compose` takes no label, so name the project `agent-<short-slug>` (`docker compose -p agent-<short-slug> up`).
  - A resource that must stay after the task (a database that the user asked for) gets no `agent.temp` label. Tell the user why it stays.

- **Remove what you created before you report the task as done:** only the resources with your labels or your `agent-` compose project, and your files in the scratchpad or the worktree. If a resource must stay for a moment, list it in your report with the command that removes it.

- **NEVER remove a resource that has no label of yours.** It can belong to the user or to another session. List it and let the user decide.

## Secrets — never in the chat

- **NEVER** ask the user to paste a secret (password, token, API key) in the chat. The chat is stored in the transcript.
- **Give the user the exact command** to keep the secret out of the chat. The user runs it in a terminal of their own (in Orca, another terminal tab of the workspace). Two safe ways:
  1. A file in the user profile, outside any repository, for example `%USERPROFILE%\.secrets\<name>` (on macOS or Linux, `~/.secrets/<name>`). In PowerShell:

     ```powershell
     New-Item -ItemType Directory -Force "$env:USERPROFILE\.secrets" | Out-Null
     $s = Read-Host -AsSecureString "Secret"
     [IO.File]::WriteAllText("$env:USERPROFILE\.secrets\<name>", [Net.NetworkCredential]::new('', $s).Password)
     ```

     `WriteAllText` writes UTF-8 with no BOM and no final newline, in Windows PowerShell 5.1 and in PowerShell 7. `Set-Content` on 5.1 uses another encoding, and a password with an accent then breaks.

  2. An environment variable that the user sets in their own terminal, for that terminal only, before the user starts `claude` in it. Claude Code then inherits the variable. In PowerShell: `$env:MY_TOKEN = [Net.NetworkCredential]::new('', (Read-Host -AsSecureString "Token")).Password`.
- Read the file inside the command that needs the secret: `TOKEN="$(cat ~/.secrets/<name>)" <cli>` in Bash, or `$env:TOKEN = [IO.File]::ReadAllText("$env:USERPROFILE\.secrets\<name>"); <cli>` in PowerShell.
- Never print the value (`echo`, `cat` or `Get-Content` alone, `set -x`, `env`, `Get-ChildItem env:`) and never write it to a file in a repository.
- Remove any secret file that you asked for, when the task no longer needs it, before you report the task as done.

## Attribution

- The user is the only author. **NEVER** add attribution to the AI agent in commits or PRs: no `Co-Authored-By`, no session trailer, no "Generated with ...".
- `settings.template.json` of this repo sets `attribution.commit` and `attribution.pr` to `""`. That only stops the automatic text: still never write it by hand.
