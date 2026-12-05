---
name: pr-approval-message
description: >-
  Writes the group message that asks for the approval of a PR. Use it when the
  user asks for the message to send to the group to approve a PR, for example
  "mensagem para aprovar o PR", "mensagem do grupo" or "mensagem de aprovação".
---

# PR approval message

When the user asks for the message to send to the group to approve a PR, reply with only this block, in Portuguese, inside a code block:

```
PR: <link do PR>
Tarefa: <título da task> (<KEY>) - https://linear.app/tolky/issue/<KEY>
Branch: <branch de origem> > <branch de destino>
```

- When the task has PRs in more than one repo for the same environment, write one block per PR, with a blank line between the blocks.
- If the task is a sub-task, add it to the `Tarefa` line: `..., sub-task de <título do pai> (<KEY do pai>)`.
- Get the task title and the parent from Linear (the Linear plugin, or the `orca-linear` skill in Orca). Build the task link from the key.
- Before you write, ask the user for anything that the user did not give and that you cannot verify:
  - the target environment or destination branch (`dev`, `features`, `homolog`, `stage` or `main`); each environment has its own PR;
  - the PR link for that environment, if the user did not send it or it does not exist yet.
- Do not guess a link or a branch. Do not add any other text to the message.
