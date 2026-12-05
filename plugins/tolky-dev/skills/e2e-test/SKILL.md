---
name: e2e-test
description: Runs an end-to-end test of a change in a web application or an API, driven by the agent, with a real login for each user profile and no secret in the chat. It works with or without a frontend - the browser part (the built-in browser of the host, or the Chrome DevTools MCP) is optional, and a backend-only change runs as a plan of HTTP requests from the shell. It is agnostic to the product, the stack, the database and the identity provider. Use it when the user says "teste end to end", "testa no navegador", "e2e com login real", "cria usuários de teste", "valida as telas com cada perfil", "roteiro de QA no navegador", "testa a API end to end" or "e2e do backend".
---

# End-to-end test with real logins

The agent tests a change the way a user meets it: it logs in as each profile and checks what each profile can see and do. The agent never sees a password, never writes to a shared system, and leaves nothing behind.

Example: a change hides the "Delete" button from the "viewer" profile. The agent creates one test account per profile, logs in as each one, opens the screen, and records "shown" or "hidden". It then calls the delete endpoint as the viewer and records the status code (403 expected).

Two forms of the test:

| Form | When | How the agent checks |
|---|---|---|
| UI + API | The change has screens | The browser of the host (table below), plus HTTP requests |
| API only | The change has no frontend, or only the backend changed | `scripts/e2e_session.py run` with a plan of HTTP requests, async waits and read-only database checks |

Scripts (standard library Python, tested in `tests/e2e_test_skill_test.py`):

- `scripts/env_hosts.py` lists the external systems in env files, without values.
- `scripts/e2e_session.py` logs in, then hands the session to the browser (`serve`) or runs a plan (`run`). A plan step is an HTTP request, a wait for an async effect (`until` + `poll`), or a read-only SQL check (`db`). The details are in `references/session-script.md`.

Run each script with its full path in this skill folder: `python <skill-dir>/scripts/<script> ...`. `<skill-dir>` is `${CLAUDE_PLUGIN_ROOT}/skills/e2e-test`. On Windows, use `py -3` when `python` is not on `PATH`.

The browser depends on the host. This skill names the Orca commands; outside Orca, use the equivalent tool of the Chrome DevTools MCP (`chrome-devtools`), and every limit below applies to it the same way:

| Step | Orca (built-in browser) | Outside Orca (Chrome DevTools MCP) |
|---|---|---|
| Reference | `orca skills get orca-cli --reference references/browser.md` | the `chrome-devtools-mcp:chrome-devtools` skill |
| Isolated tab | `orca tab profile create --label e2e-<slug> --scope isolated --json`, then `orca tab create --profile <id> --json` | `new_page` with `isolatedContext: "e2e-<slug>-<timestamp>"` (a new name for each run: a context keeps its cookies until the MCP server stops) and `url: "about:blank"` |
| Navigate | `orca goto --page <id> --url <url> --json` | `navigate_page` with `pageId` and `type: "url"` (no `select_page`: it prints the URLs of every page) |
| Read the page | `orca eval --page <id> --expression <js> --json` | `evaluate_script` |
| Close | `orca tab close --page <id>`, then `orca tab profile delete --profile <id>` | log out in the application, then `close_page` for each page of the context. `close_page` does not end the context: its cookies stay until the MCP server stops, so never reuse its name |

With neither browser (no Orca and no Chrome DevTools MCP), use the API-only form, or ask the user which browser tool to use. Before the first browser command, read the reference of the row that you use.

## Limits (read first)

- **NEVER write to a shared or production system.** Writes go only to a local copy or to a sandbox, and only after the user agrees in this conversation. A sandbox write is only for the accounts and data that this session creates.
- **NEVER put a secret in the chat, in a tool input, or in a file inside a repository.** A tool input goes into the transcript, and so does a command output. Thus NEVER type a password into the browser with `orca fill` or `orca type` (or `fill`, `fill_form` and `type_text` of the Chrome DevTools MCP), and NEVER run `orca cookie get` or a script that reads `document.cookie`, which print the session cookies. NEVER run `get_network_request` of the Chrome DevTools MCP: it prints the `Cookie` and `Set-Cookie` headers (also HttpOnly cookies) and the request and response bodies (a login body holds the password). Read the status codes with `evaluate_script` and the resource timing instead (section 4).
- **NEVER let a URL with a secret reach the transcript.** `orca goto`, `orca tab list`, `orca tab create`, `orca snapshot --urls` and an `orca click` or `orca eval` that navigates print page URLs, and so does every tool of the Chrome DevTools MCP that returns the page list, a snapshot or the network log: `list_pages`, `new_page`, `navigate_page`, `select_page`, `close_page`, `resize_page`, `handle_dialog`, `take_snapshot`, `wait_for`, `list_network_requests`, and an input tool (`click`, `hover`, `fill`, `fill_form`, `press_key`, `drag`, `upload_file`) with `includeSnapshot: true`. After a login in the context, NEVER run `list_network_requests`: it lists the earlier URLs, also an OAuth callback with its `code`. Thus:
  - **Never trigger a control that starts a login, an SSO or an OAuth flow:** a "Sign in" or "Entrar com SSO" button, a link to the identity provider, a "log in again" prompt, or a navigation to an application route while the application has no session (the identity provider can already have one). An identity provider that already has a session completes the redirects inside that one action, and the answer shows the final URL with the code. Use `serve` (section 3), or the user does that step by hand in the isolated tab. When the application asks for a new login in the middle of a test, stop and give that step to the user.
  - After a manual login, ask the user to confirm that the address bar holds no `code`, `token` or `session` value before your next browser command.
  - If any answer shows a URL with a `code`, `session_code`, `access_token`, `id_token`, `refresh_token`, `token` or session id parameter, stop the browser part at once. The login page of an identity provider, with `client_id`, `redirect_uri`, `state`, `nonce` or `code_challenge`, is expected and is not a leak. Do not repeat the URL. Report it as a "vazamento no transcript" finding (the command and the step, never the value), and ask the user to sign out that session or revoke the token, because the value is now in the transcript. Continue with the HTTP flow (`e2e_session.py`), or let the user do that part by hand.
  - If the application keeps a token in its URL, do not use the browser part for it. Use the HTTP flow.
- **NEVER return the whole body of a session, auth or "me" endpoint** (`/api/me`, `/api/auth/session`, a token endpoint) from the browser: it can hold a token. Return one field, as the identity snippet of `references/session-script.md` does.
- **NEVER print real personal data** from a copied database, in the chat or in the report.
- **NEVER stop a process that you did not start.** Choose a free port instead.
- **No workers for the test run.** The flow is sequential and uses one browser. Workers can fix the findings afterwards.
- Every decision point below says "Ask". Ask the user and wait for the answer.

## 1. Scope and environment

1. Read the change: the PR, the diff or the task.
2. Choose the form of the test: UI + API, or API only.
3. Write the test matrix: profile × screen, route or endpoint × expected result. The expected result is one of: shown, hidden, allowed, denied.
4. Find how each application runs locally: the start scripts, how the env files load, the ports, and the proxies.
5. Before you rely on an override, check which value wins: the inline env var or the env file. Use one harmless key (for example a port) and a small test.
6. List the ports in use. Inside Orca, run `orca ports --all --json`. In any other host, run `lsof -nP -iTCP -sTCP:LISTEN`. Choose free ports for everything that you start.
7. List the external systems: `python <skill-dir>/scripts/env_hosts.py <env files>`. The script prints hosts and flags, never secret values. Do not `cat` an env file.
8. Classify each system as local, sandbox, or shared/production. The `[local]`/`[remote]` hint of the script is only a hint. A remote host is shared until the user says that it is a sandbox.
9. Plan the data: test against a copy of the data, not the user's working database. A copy in Docker gets the owner labels of the global rules ("Temporary resources").
10. **Ask** the user to confirm the matrix, the classification of each system, and every write that the test needs.
11. Give the user the exact command to start each application, one terminal each, with the overrides. The user runs them and says when the applications are up.
12. Inside Orca, find the port of the application with `orca ports --worktree current --json`. Check each application with an HTTP probe (`curl -s -o /dev/null -w '%{http_code}' <url>`). A 401, a 403 or a redirect to the login counts as "up". If an application does not answer, never read its raw log, and never ask the user to paste it: any line can hold a database URL with a password, a cookie or a header. Ask the user to read the log in their own terminal and to tell you the error.

## 2. Test accounts and data

1. Propose one test account for each profile in the matrix, as a table: profile, permissions, scenario.
2. **Ask** which mailbox receives the account emails, so that only the user controls the accounts. A plus address (`name+qa-admin@domain`) gives one address per account.
3. Log in with the privileged account (phase 3, `login-check`). Read the current session and confirm that it has the privileged permission. A wrong permission means that the user must fix the account and log in again.
4. Write the data setup as one plan file in the session scratchpad (`setup.jsonl`, format in `references/session-script.md`). Pass every file to the scripts with its absolute scratchpad path, so that no file lands in the application repository. The setup:
   - creates the data through the application's own API with the privileged session, never with direct database writes. The creation then also tests the application and runs its side effects (account creation, permission sync);
   - gives every record a clear test prefix (`{{prefix}}`, for example `QA-E2E`);
   - uses synthetic values only. When a field has a check digit (a tax id, a card number), compute a valid one before you write the plan;
   - records the ids that it creates (`capture`, `--captures-out`);
   - stops at the first error with the status and the message (`--stop-on-fail`).
5. When a business rule blocks a step, fix the plan and run it again from a clean state. The final version must run in one pass on another environment, with only `--app-url`, `--api-url` and `--var` changed.
6. After the setup, read back the effective permissions of each account (a plan with one read per account). Fix any difference before the tests.

## 3. Login without exposing secrets

1. Ask the user to write the password to a file in the session scratchpad, outside the chat (the "Secrets" rule of the global rules). Give the exact command, with the real path, for the user to run in a terminal of their own. PowerShell: `$p = Read-Host -AsSecureString; [Net.NetworkCredential]::new('', $p).Password | Set-Content -NoNewline -Path '<scratchpad>\password'`. Bash: `( umask 077 && read -rs P && printf '%s' "$P" > "<scratchpad>/password" )`. Pass only that path to the scripts (`--password-file`).
   - Ask only once when the user says that all test accounts share one password.
   - For an API key or a token, ask for a file in the form `Name: value` and pass it with `--header-file`.
2. If an account has no password or has a pending required action (verify email, update password), **ask** the user before you set a password. Set it only on accounts that this session created. Check each account's identity first.
3. Check the login: `e2e_session.py login-check` with `--check-path` on an endpoint that needs a session. A failure prints only the page structure (title, form ids, field names, error text). Read it and adjust `--username-field`, `--password-field` or the login URL.
4. If the script cannot log in (an IdP page that JavaScript builds, MFA, a captcha), fall back: the user logs in by hand in the isolated tab, and you continue from there. For the API-only form, ask the user for a token file instead.

### Give the session to the browser (UI form only)

The session goes from the script to the browser through a one-shot local HTTP server. The server answers one request with `Set-Cookie` and a redirect to the application. Cookies on the same local host are shared across ports, so the application gets the cookies. The cookie value never appears in the chat.

`serve` works only on a loopback host (`localhost`, `127.0.0.1`, `::1`, `*.localhost`). On a staging domain, use the manual login fallback.

1. Open an isolated tab (outside Orca: `new_page` with `isolatedContext`, from the table above):
   1. Create a browser profile for the test: `orca tab profile create --label e2e-<short-slug> --scope isolated --json`. `orca tab profile list --json` lists the profiles.
   2. Open a tab with that profile: `orca tab create --profile <profile id> --json`.
   3. Keep the returned `browserPageId`, and pass it as `--page` to every browser command. The user's own browser session stays intact.
2. Start `e2e_session.py serve` with the Bash tool and `run_in_background: true`.
3. Wait for the `SERVE` or `FAILED` line in the output file with `Monitor` and an until-loop. Do not use a foreground `sleep`.
4. On `SERVE`, navigate the isolated tab to the printed URL: `orca goto --page <browserPageId> --url <url> --json`. The URL uses the same host name as the application: `localhost` and `127.0.0.1` keep separate cookies. Open the application with the same host name too, because a different origin does not get the cookies.
5. Confirm `DELIVERED` in the output, and confirm the identity in the page: the visible user name, or the identity snippet of `references/session-script.md` in `orca eval`. The snippet returns one field of the "me" endpoint, never the whole body.
6. Test one account at a time. To switch accounts, run `serve` again for the next account, and confirm the identity again before the next tests.

### Impersonation

If the application has impersonation, first check that an impersonated session can call the API. Report a failure as a finding and fall back to real logins.

## 4. Run the tests

### Browser (UI form)

1. Follow the browser reference of the host for navigation, controls, waits and snapshots.
2. Read the results with `orca eval --page <browserPageId> --expression <js> --json` (outside Orca, `evaluate_script`): the target elements (headings, buttons, counts, the dialog), the notifications, the option lists. Snippets are in `references/session-script.md`. On a copied database, the page shows real data: read only the target elements, and filter a list to the rows with the test prefix. Never dump the whole page text.
3. Read the failed requests from the browser's resource timing (`responseStatus` >= 400).
4. Check the access rules with `fetch` inside the logged-in page (`credentials: "include"`): reads and harmless writes only. Record the status codes.

### API (both forms)

1. Write the test plan (`tests.jsonl`): one line per matrix row, with `expect` set to the expected status (for example 200 for allowed, 403 for denied).
2. Run it once per account: `e2e_session.py run tests.jsonl` with that account's login. Each line prints PASS or FAIL with the status.
3. **Async effects** (a queue job, an email record, a webhook delivery, a status that changes later): add `until` and `poll` to the step that reads the result. The step repeats the read until the condition holds, and fails at the timeout. Never use a fixed `sleep` to wait for a job. If the application exposes no read for the effect, use a database check (next step), or report the effect as "not verified".
4. **Database checks** (read only): add a `db` step to confirm the stored state after an API call, for example the status of an order or the row of an outbox. The rules:
   - Only on the local copy of the data, or on a sandbox that the user approved for reads in this conversation. NEVER on a shared or production database.
   - Open the database session in read-only mode in `--db-command` (examples in `references/session-script.md`). The script also refuses a query that is not a single `SELECT`, `WITH`, `SHOW`, `EXPLAIN`, `VALUES` or `TABLE`, or that holds a write word. The read-only session is the real guard. The word check is only a second layer.
   - Select only the ids, statuses and counts of the rows with the test prefix. NEVER select personal columns (name, email, phone, document) or use `SELECT *`. A failed step prints the output, so the output must hold no real data.
   - Give the database password to the CLI through an environment variable read from the secret file in the same command, never inline in `--db-command`.

### Rules for both

- **Every "denied" write row needs a positive control.** Send the same request with the privileged account and expect 2xx. A cookie session from the script sends no CSRF header, and many frameworks reject every write without it: 403 (Django, Express), 422 (Rails), 419 (Laravel). If the privileged account also gets the rejection, mark the denied row as "invalid evidence (CSRF or configuration)", never as pass.
- **NEVER click or call a destructive control to prove that the application denies it.** Rely on the automated backend tests for that rule. Report a visible control that the user cannot use as a UX finding.
- After a failed creation, check that no orphan record stays (rollback): read the list again.
- When a test needs a temporary change (a flag, a permission), create the change with the privileged session, run the test, and then remove the change.
- Mark each item as pass or fail, with its evidence: the visible text or the status code.
- Classify each finding: caused by the change, pre-existing, environment or configuration, or a small UX issue.

## 5. Cleanup and report

1. Remove what the tests left:
   - extra records outside the setup plan (with the privileged session, through the API);
   - the one-shot servers that are still running (stop only the background tasks that you started);
   - the isolated tabs (`orca tab close --page <browserPageId>` for each one), then the test profile (`orca tab profile delete --profile <profile id>`); outside Orca, `close_page` for each page of the isolated context;
   - the secret files (`rm -f <path>` for each secret file that the user wrote for this test);
   - the temporary containers and volumes that you created (only the ones with your labels).
2. Keep the user's own session, and the test accounts and data that the user wants to keep.
3. List what stays and the command that removes it.
4. Offer to copy the setup plan to the application repository (for example `scripts/qa/`). The plan holds no secret, because the credentials come from files.
5. Write the report in Portuguese (pt-BR), in the user's response style. Use the template in `references/report-template.md`:
   - a table per profile with what you tested and the result;
   - the findings, with `file:line` and the cause;
   - what changed in each external system;
   - the paths of the setup plan, the test plan and the commands that run them.
6. Offer a page for the QA team, in Portuguese (pt-BR): the accounts, the steps and the expected results. Offer it as a file, or in Orca as an Orca chat visual. The page NEVER contains a password.
