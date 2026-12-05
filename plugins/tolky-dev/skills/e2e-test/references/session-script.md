# `e2e_session.py` reference

The script logs in as one account and keeps the session (cookies, token, headers) in memory. It never prints a password, a cookie value, a token, a header value or a URL query string.

```
e2e_session.py ACTION [PLAN] --app-url URL AUTH [options]
```

## Actions

| Action | What it does | Output |
|---|---|---|
| `login-check` | Logs in, runs `--check-path` if given, and exits | `LOGIN OK user=<name>` |
| `serve` | Logs in, then serves the cookies once to the browser | `LOGIN OK ...`, `SERVE <url> ...`, then `DELIVERED` |
| `run PLAN` | Logs in, then runs each line of the plan | one `PASS`/`FAIL` line per step, then `DONE <n> failed` |

Exit codes: 0 success, 1 a plan step failed, 2 login or usage error (`FAILED: ...` or `ERROR: ...`), 3 `serve` timed out (`NOT DELIVERED`).

## Auth (choose one)

| Option | For | Notes |
|---|---|---|
| `--form-login START_URL` | A web login with an HTML form (Keycloak, most server-rendered IdPs, an app login page) | Follows the redirect from `START_URL`, fills the form, follows the redirects back. Handles a username-first form and an auto-submit `form_post` page. |
| `--token-login URL` | An API login endpoint, or an OAuth token endpoint | POSTs the credentials. `--token-key` reads the token (dot path) and sends `Authorization: Bearer`. Without `--token-key`, it keeps only the cookies. |
| `--header-file FILE` | An API key or a token that the user gives | Each line is `Name: value`. The user writes the file outside the chat (the "Secrets" rule of the global rules). |
| `--no-auth` | Anonymous requests | For the "denied without login" rows of the matrix. |

`--form-login` and `--token-login` need `--username` and `--password-file`.

Form options: `--username-field NAME`, `--password-field NAME` when the guess picks the wrong input.

Token options: `--login-encoding json|form` (default `json`), `--user-key` (default `username`), `--password-key` (default `password`), `--extra key=value` (repeat), `--token-key path`.

Common options: `--api-url URL` (base of the API requests, default `--app-url`), `--check-path PATH` (a GET that must answer 2xx after the login), `--http-timeout SECONDS`.

### Examples

Web login through an IdP:

```sh
python <skill-dir>/scripts/e2e_session.py login-check \
  --app-url http://localhost:3000 --form-login http://localhost:3000/login \
  --username qa.admin+e2e@example.com --password-file "<password file>" \
  --check-path /api/me
```

JSON login endpoint that returns `{"data": {"accessToken": "..."}}`:

```sh
python <skill-dir>/scripts/e2e_session.py run <scratchpad>/tests.jsonl \
  --app-url http://localhost:8000 --token-login http://localhost:8000/auth/login \
  --user-key email --password-key password --token-key data.accessToken \
  --username qa.viewer+e2e@example.com --password-file "<path>"
```

OAuth password grant (only on a sandbox or local IdP that allows it):

```sh
python <skill-dir>/scripts/e2e_session.py run <scratchpad>/tests.jsonl \
  --app-url http://localhost:8000 \
  --token-login http://localhost:8080/realms/test/protocol/openid-connect/token \
  --login-encoding form --extra grant_type=password --extra client_id=<public client> \
  --token-key access_token --username qa.viewer+e2e@example.com --password-file "<path>"
```

## `serve` options

- `--port N`: the port of the one-shot server. The default 0 picks a free port.
- `--redirect URL`: where the browser goes after it gets the cookies. The default is `--app-url`.
- `--timeout SECONDS`: how long the server waits for the browser (default 180).

What `serve` does with the cookies:

- It sends only the cookies of the application host, with no `Domain`, so they apply to every port of that host.
- It keeps `Path`, `HttpOnly` and the expiry.
- It drops `Secure` on plain `http`, except for the `__Secure-` and `__Host-` names. `SameSite=None` without `Secure` becomes `Lax`.
- The served URL has a random path. A request to any other path gets 404 and does not use the delivery.

`serve` refuses a token or header login, because the browser cannot take a bearer token. It refuses a host that is not loopback.

## Plan format (`run`)

A plan is a JSON Lines file: one JSON object per line. An empty line and a line that starts with `#` are skipped.

| Field | Required | Meaning |
|---|---|---|
| `name` | no | The label in the output |
| `method` | yes | `GET`, `POST`, `PUT`, `PATCH`, `DELETE` |
| `path` | yes | Joined to `--api-url`. Can hold `{{var}}` |
| `body` | no | A JSON body. String values can hold `{{var}}` |
| `expect` | no | An expected status or a list of them. Default `[200]` |
| `capture` | no | `{"var": "dot.path"}`: reads a value from the JSON response for the next steps |
| `until` | no | A condition on the JSON response: `{"path": "status", "equals": "done"}`, `{"path": "status", "in": ["done", "failed"]}` or `{"path": "result.id", "exists": true}`. The step passes only when the status is expected and the condition holds |
| `poll` | no | `{"timeout": 30, "interval": 1}` (seconds, timeout at most 600): repeats the step until it passes or the timeout ends. Works for HTTP steps and `db` steps |
| `db` | instead of `method` and `path` | A read-only SQL query, sent on stdin to `--db-command`. Can hold `{{var}}` |
| `expect_rows` | no (`db`) | The expected number of non-empty output lines |
| `expect_output` | no (`db`) | The expected output, compared after trimming |

Variables come from `--var key=value` and from `capture`. A missing variable fails the step.

The script does not follow redirects in `run`, so a redirect to the login shows as a 302, not as a 200 login page.

Run options: `--var key=value` (repeat), `--stop-on-fail`, `--captures-out FILE` (writes the captured values as JSON, for example the created ids), `--db-command CMD` (the database CLI for `db` steps), `--db-timeout SECONDS` (one query, default 30).

### Async effects

A step with `until` and `poll` waits for a background effect. Example: the API accepts an export, and a worker finishes it later.

```jsonl
{"name": "start the export", "method": "POST", "path": "/api/exports", "body": {"name": "{{prefix}} export"}, "expect": 202, "capture": {"exportId": "id"}}
{"name": "export finishes", "method": "GET", "path": "/api/exports/{{exportId}}", "until": {"path": "status", "in": ["done", "failed"]}, "poll": {"timeout": 60, "interval": 2}}
{"name": "export succeeded", "method": "GET", "path": "/api/exports/{{exportId}}", "until": {"path": "status", "equals": "done"}}
```

The second step waits for any final state. The third step then says which one it is, so a failed job shows as a clear FAIL and not as a timeout.

When the condition does not hold, the output line is `until not met: <path>=<value>`. The value shows only when it is a short scalar (for example `pending`). Any other value shows only its type.

### Database checks

A `db` step runs one query through `--db-command` and compares the output. The script never prints the command, and it masks a URL password, `password=...` and JWT values in a database error.

The script refuses, without running it, a query that:

- is not a single statement;
- does not start with `SELECT`, `WITH`, `SHOW`, `EXPLAIN`, `VALUES` or `TABLE`;
- holds a write word outside a string literal (`INSERT`, `UPDATE`, `DELETE`, `INTO`, `SET`, `nextval`, and others). A function or a column with one of these names (for example `replace()`) is refused too. Rewrite the query.

This check is a second layer. The first guard is a read-only session. Use one of these commands, with one result row per line and no header:

| Database | `--db-command` |
|---|---|
| PostgreSQL | `env PGOPTIONS='-c default_transaction_read_only=on' psql -X -At -v ON_ERROR_STOP=1 -h localhost -p <port> -U <user> <db>` |
| MySQL / MariaDB | `mysql -N -B --init-command='SET SESSION TRANSACTION READ ONLY' -h 127.0.0.1 -P <port> -u <user> <db>` |
| SQLite | `sqlite3 -readonly <file>` |

The password goes in an environment variable in the same Bash command, read from the secret file that the user wrote:

```sh
PGPASSWORD="$(cat '<database password file>')" python <skill-dir>/scripts/e2e_session.py run <scratchpad>/tests.jsonl \
  --app-url http://localhost:8000 --token-login ... \
  --db-command "env PGOPTIONS='-c default_transaction_read_only=on' psql -X -At -v ON_ERROR_STOP=1 -h localhost -p 55432 -U app app_copy"
```

For MySQL, use `MYSQL_PWD` the same way. Never write the password inside `--db-command`.

Example steps:

```jsonl
{"name": "order stored as paid", "db": "SELECT status FROM orders WHERE ref = '{{prefix}}-1'", "expect_output": "paid"}
{"name": "outbox has the event", "db": "SELECT count(*) FROM outbox WHERE aggregate_id = '{{orderId}}'", "expect_output": "1", "poll": {"timeout": 30, "interval": 1}}
{"name": "no orphan after the failed create", "db": "SELECT count(*) FROM orders WHERE ref LIKE '{{prefix}}-orphan%'", "expect_output": "0"}
```

Select only ids, statuses and counts of the test-prefixed rows. A failed step prints up to 300 characters of the output.

Other databases (MongoDB, Redis, a queue) have no `db` step. Read them by hand with a read-only command, under the same rules, or report the effect as "not verified".

On a failure, the script prints:

- for a 2xx or 3xx status (for example "expect 403, got 200"), only the shape of the JSON body: keys, types and list lengths. The body of an unexpected success can hold real data;
- for a 4xx or 5xx status, the first 500 characters of the body. The value of every key that looks secret (token, password, session, key, code, access, refresh ...) and every JWT-shaped value becomes `***`.

A denied write row needs a positive control: the same request with the privileged account, which expects 2xx. Without CSRF headers, many frameworks reject every write, so a 403 alone does not prove the permission rule.

Example `setup.jsonl`:

```jsonl
{"name": "create the viewer role", "method": "POST", "path": "/api/roles", "body": {"name": "{{prefix}} viewer", "permissions": ["orders.read"]}, "expect": 201, "capture": {"viewerRoleId": "id"}}
{"name": "create the viewer account", "method": "POST", "path": "/api/users", "body": {"email": "qa+viewer@example.com", "name": "{{prefix}} Viewer", "roleId": "{{viewerRoleId}}"}, "expect": 201, "capture": {"viewerId": "id"}}
{"name": "read back the permissions", "method": "GET", "path": "/api/users/{{viewerId}}/permissions", "expect": 200}
```

```sh
python <skill-dir>/scripts/e2e_session.py run <scratchpad>/setup.jsonl --stop-on-fail \
  --var prefix=QA-E2E --captures-out <scratchpad>/ids.json \
  --app-url http://localhost:8000 --token-login ... --username <admin> --password-file "<path>"
```

Example `tests.jsonl` for the viewer:

```jsonl
{"name": "viewer lists orders", "method": "GET", "path": "/api/orders", "expect": 200}
{"name": "viewer cannot export", "method": "POST", "path": "/api/orders/export", "body": {}, "expect": 403}
```

The rule "never call a destructive control to prove a denial" applies to the plan too. A denied `DELETE` that the backend accepts by mistake deletes real data. Use a harmless write (an export, a draft) to check a denial.

## Browser snippets (`orca eval --page <browserPageId> --expression`)

Read only the target elements. On a copied database, the page shows real data, so never dump the whole page text.

Headings and buttons of the main area or of the open dialog:

```js
[...(document.querySelector('[role="dialog"]') || document.querySelector('main') || document.body).querySelectorAll('h1, h2, h3, button, [role="button"]')].map(e => e.innerText.trim()).filter(Boolean)
```

Rows of a table or a list, filtered to the test prefix:

```js
[...document.querySelectorAll('tr, [role="row"], li')].map(e => e.innerText.trim()).filter(t => t.includes('QA-E2E'))
```

Notifications (toasts, alerts):

```js
[...document.querySelectorAll('[role="alert"], [role="status"], .toast, .notification')].map(e => e.innerText.trim()).filter(Boolean)
```

Options of a select or a listbox:

```js
[...document.querySelectorAll('select option, [role="option"]')].map(e => e.innerText.trim())
```

Failed requests since the page load (Chrome `responseStatus`):

```js
performance.getEntriesByType('resource').filter(e => e.responseStatus >= 400).map(e => ({url: e.name.split('?')[0], status: e.responseStatus}))
```

Identity of the logged-in account. A "me" or session endpoint (`/api/me`, `/api/auth/session`) can return a token next to the user, so the snippet returns one field only. Replace `/api/me` and `email` with the endpoint and the field of the application:

```js
(async () => { const r = await fetch('/api/me', {credentials: 'include'}); return {status: r.status, email: r.ok ? (await r.json()).email : null}; })()
```

Access probes inside the logged-in page (reads and harmless writes only). They return only the status, never the body:

```js
Promise.all([
  ['GET', '/api/me'],
  ['GET', '/api/admin/settings'],
].map(([method, path]) => fetch(path, {method, credentials: 'include'}).then(r => ({method, path, status: r.status}))))
```

## Limits of the script

- It does not run JavaScript. An IdP page that JavaScript builds, MFA and a captcha need the manual login fallback.
- It reads only HTML forms. A login that posts JSON from a SPA uses `--token-login` on the same endpoint.
- The test (`tests/e2e_test_skill_test.py`) proves the `Set-Cookie` headers, not that a real browser stores them. If the application is still logged out after `DELIVERED`, check the cookie names in the `LOGIN OK` line and use the manual login.
