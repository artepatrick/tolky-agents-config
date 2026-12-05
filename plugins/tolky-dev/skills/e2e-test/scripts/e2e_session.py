#!/usr/bin/env python3
"""Log in as one test account and use the session without printing it.

Actions:
  login-check  log in, confirm the session, and exit.
  serve        hand the session cookies to a browser through a one-shot local HTTP server.
  run PLAN     run a JSON Lines plan with the session and print each result. A step is an
               HTTP request (optionally repeated until a JSON condition holds, for async
               effects) or a read-only SQL query through --db-command.

Auth (choose one):
  --form-login START_URL   follow the login redirect and submit the HTML login form(s).
  --token-login URL        POST the credentials (JSON or form) and read a token and/or cookies.
  --header-file FILE       send the static header lines in FILE (for example an API key).
  --no-auth                send no credentials.

The password and the header values come only from files. The output never contains a
password, a cookie value, a token, a header value, or a URL query string. A login failure
prints the page structure (title, form ids, field names and types, error text) only. A
failed step with a 2xx/3xx status prints only the shape of the body (it can hold real
data); a 4xx/5xx body prints masked (secret-looking keys and JWT-shaped values).

Standard library only. Python 3.9 or later.
"""
import argparse
import http.cookiejar
import http.server
import json
import os
import re
import secrets
import shlex
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

LOOPBACK_HOSTS = {"localhost", "127.0.0.1", "::1"}
SECRET_KEY_RE = re.compile(
    r"pass|secret|token|cookie|authorization|api[_-]?key|session|credential|private|code|jwt|bearer"
    r"|^access$|^refresh$",
    re.I,
)
JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*")
USERNAME_NAME_RE = re.compile(r"user|email|login|identifier|account", re.I)
ERROR_MARK_RE = re.compile(r"error|alert|danger|invalid|feedback", re.I)
VOID_TAGS = {"input", "br", "img", "meta", "link", "hr", "source", "area", "base", "col", "wbr"}
MAX_FORM_STEPS = 6
BODY_PREVIEW = 500


class LoginError(Exception):
    """A login failure. `structure` holds a safe description of the last page."""

    def __init__(self, message, structure=None):
        super().__init__(message)
        self.structure = structure or []


# --- output safety --------------------------------------------------------------------


def safe_url(url):
    """Scheme, host, port and path only: no query, no fragment, no user info."""
    parts = urllib.parse.urlsplit(url)
    host = parts.hostname or ""
    if ":" in host:
        host = "[" + host + "]"
    netloc = host + (":" + str(parts.port) if parts.port else "")
    return urllib.parse.urlunsplit((parts.scheme, netloc, parts.path or "/", "", ""))


def masked_path(path):
    """A request path with the values of secret-looking query keys replaced by ***."""
    parts = urllib.parse.urlsplit(path)
    if not parts.query:
        return path
    pairs = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
    query = "&".join(
        k + "=" + ("***" if SECRET_KEY_RE.search(k) else v) for k, v in pairs
    )
    return urllib.parse.urlunsplit(("", "", parts.path, query, ""))


def mask_json(value):
    if isinstance(value, dict):
        return {
            k: ("***" if SECRET_KEY_RE.search(str(k)) else mask_json(v)) for k, v in value.items()
        }
    if isinstance(value, list):
        return [mask_json(v) for v in value]
    if isinstance(value, str):
        return JWT_RE.sub("***", value)
    return value


def body_preview(raw):
    """The start of an error body, with secret-looking keys and JWT-shaped values masked."""
    text = raw.decode("utf-8", "replace")
    try:
        text = json.dumps(mask_json(json.loads(text)), ensure_ascii=False)
    except ValueError:
        text = JWT_RE.sub("***", re.sub(r"(?i)(bearer\s+)\S+", r"\1***", text))
    return text[:BODY_PREVIEW]


def shape(value, depth=0):
    """The structure of a JSON value without its data: keys, types and list lengths."""
    if isinstance(value, dict):
        if depth >= 2:
            return "{%d keys}" % len(value)
        return "{" + ", ".join("%s: %s" % (k, shape(v, depth + 1)) for k, v in value.items()) + "}"
    if isinstance(value, list):
        inner = shape(value[0], depth) if value else ""
        return "list[%d]%s" % (len(value), (" of " + inner) if inner else "")
    return type(value).__name__.replace("NoneType", "null")


def body_shape(raw):
    try:
        return shape(json.loads(raw.decode("utf-8", "replace")))[:BODY_PREVIEW]
    except ValueError:
        return "<non-JSON body, %d bytes>" % len(raw)


def failure_body(status, raw):
    """A 2xx or 3xx body can hold real data (a list the profile must not see): show its shape."""
    if 200 <= status < 400:
        return "shape: " + body_shape(raw)
    return "body: " + body_preview(raw)


def say(line):
    print(line, flush=True)


# --- HTML forms -----------------------------------------------------------------------


class PageParser(HTMLParser):
    """Collects the title, the forms with their inputs, and the text of error elements."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.forms = []
        self.errors = []
        self._form = None
        self._in_title = False
        self._err_stack = []
        self._err_text = []

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "title":
            self._in_title = True
        if tag == "form":
            self._form = {
                "id": a.get("id", ""),
                "action": a.get("action", ""),
                "method": (a.get("method") or "get").lower(),
                "inputs": [],
                "submit": None,
            }
            self.forms.append(self._form)
        if self._form is not None:
            if tag == "input":
                kind = (a.get("type") or "text").lower()
                name = a.get("name", "")
                if kind == "submit":
                    if name and self._form["submit"] is None:
                        self._form["submit"] = (name, a.get("value", ""))
                elif kind not in ("button", "reset", "image", "file"):
                    self._form["inputs"].append(
                        {"name": name, "type": kind, "value": a.get("value", "")}
                    )
            elif tag == "button":
                kind = (a.get("type") or "submit").lower()
                name = a.get("name", "")
                if kind == "submit" and name and self._form["submit"] is None:
                    self._form["submit"] = (name, a.get("value", ""))
            elif tag in ("select", "textarea") and a.get("name"):
                self._form["inputs"].append({"name": a["name"], "type": tag, "value": ""})
        marker = " ".join((a.get("class", ""), a.get("id", ""), a.get("role", "")))
        if tag not in VOID_TAGS:
            if self._err_stack:
                self._err_stack.append(tag)
            elif ERROR_MARK_RE.search(marker):
                self._err_stack.append(tag)
                self._err_text = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "form":
            self._form = None
        if self._err_stack and self._err_stack[-1] == tag:
            self._err_stack.pop()
            if not self._err_stack:
                text = " ".join(" ".join(self._err_text).split())
                if text:
                    self.errors.append(text[:200])

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._err_stack:
            self._err_text.append(data)


def parse_page(raw):
    parser = PageParser()
    parser.feed(raw.decode("utf-8", "replace"))
    parser.raw = raw
    return parser


def page_structure(url, page):
    """A safe description of a page: never a field value."""
    lines = ["page: " + safe_url(url), "title: " + " ".join(page.title.split())]
    for form in page.forms:
        fields = ", ".join(
            "%s(%s)" % (i["name"] or "-", i["type"]) for i in form["inputs"]
        )
        lines.append(
            "form id=%s method=%s action=%s fields=[%s]"
            % (form["id"] or "-", form["method"], safe_url(form["action"] or url), fields)
        )
    for err in page.errors:
        lines.append("error text: " + err)
    if not page.forms:
        lines.append("no form on the page")
    return lines


def visible_inputs(form):
    return [i for i in form["inputs"] if i["type"] not in ("hidden", "checkbox", "radio")]


def username_input(form, wanted):
    for i in visible_inputs(form):
        if wanted and i["name"] == wanted:
            return i
    if wanted:
        return None
    for i in visible_inputs(form):
        if i["type"] in ("text", "email") and USERNAME_NAME_RE.search(i["name"]):
            return i
    for i in visible_inputs(form):
        if i["type"] in ("text", "email"):
            return i
    return None


def password_input(form, wanted):
    for i in form["inputs"]:
        if i["type"] == "password" and (not wanted or i["name"] == wanted):
            return i
    return None


def origin(url):
    parts = urllib.parse.urlsplit(url)
    port = parts.port or (443 if parts.scheme == "https" else 80)
    return (parts.scheme, (parts.hostname or "").lower(), port)


def classify_form(page, url, args, password_sent):
    """Returns (form, kind) with kind in password / username / auto, or (None, None)."""
    for form in page.forms:
        if password_input(form, args.password_field):
            return form, "password"
    if not password_sent:
        for form in page.forms:
            user = username_input(form, args.username_field)
            if user and len(visible_inputs(form)) == 1:
                return form, "username"
    # An auto-submit page (OIDC form_post, SAML POST binding): one form, hidden fields only,
    # an inline submit() call, and a target on another origin. A logout form with a CSRF
    # field fails the origin check, so the script never submits it.
    if len(page.forms) == 1:
        form = page.forms[0]
        target = urllib.parse.urljoin(url, form["action"] or url)
        if (
            form["inputs"]
            and not visible_inputs(form)
            and b"submit()" in page.raw
            and origin(target) != origin(url)
        ):
            return form, "auto"
    return None, None


# --- session --------------------------------------------------------------------------


class LoopbackSecurePolicy(http.cookiejar.DefaultCookiePolicy):
    """Sends a Secure cookie over plain http to a loopback host, as browsers do for localhost."""

    def return_ok_secure(self, cookie, request):
        host = (urllib.parse.urlsplit(request.get_full_url()).hostname or "").lower()
        if host in LOOPBACK_HOSTS or host.endswith(".localhost"):
            return True
        return super().return_ok_secure(cookie, request)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_secret_file(path, what):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            value = fh.read().rstrip("\r\n")
    except (OSError, UnicodeDecodeError) as exc:
        raise LoginError("cannot read the %s file (%s)" % (what, exc.__class__.__name__))
    if not value:
        raise LoginError("the %s file is empty" % what)
    return value


def read_header_file(path):
    headers = {}
    for line in read_secret_file(path, "header").splitlines():
        if not line.strip():
            continue
        name, sep, value = line.partition(":")
        if not sep or not name.strip():
            raise LoginError("the header file has a line without 'Name: value'")
        headers[name.strip()] = value.strip()
    return headers


def dot_get(data, path):
    for key in path.split("."):
        if isinstance(data, list) and key.isdigit():
            data = data[int(key)]
        elif isinstance(data, dict) and key in data:
            data = data[key]
        else:
            raise KeyError(path)
    return data


class Session:
    """A logged-in HTTP session. The cookies and headers stay in memory."""

    def __init__(self, app_url, api_url=None, timeout=20):
        self.app_url = app_url
        self.api_url = api_url or app_url
        self.timeout = timeout
        self.jar = http.cookiejar.CookieJar(policy=LoopbackSecurePolicy())
        self.headers = {}
        cookies = urllib.request.HTTPCookieProcessor(self.jar)
        self.follow = urllib.request.build_opener(cookies)
        self.direct = urllib.request.build_opener(cookies, NoRedirect())

    def _open(self, opener, req):
        for name, value in self.headers.items():
            req.add_header(name, value)
        try:
            resp = opener.open(req, timeout=self.timeout)
            return resp.status, resp.geturl(), resp.read(), resp.headers
        except urllib.error.HTTPError as exc:
            return exc.code, exc.geturl(), exc.read(), exc.headers

    def get_following(self, url):
        return self._open(self.follow, urllib.request.Request(url))

    def post_form_following(self, url, fields):
        data = urllib.parse.urlencode(fields).encode()
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        return self._open(self.follow, req)

    def request(self, method, path, body=None, headers=None):
        """One request to the API, without following redirects. Returns (status, raw body)."""
        url = urllib.parse.urljoin(self.api_url.rstrip("/") + "/", path.lstrip("/"))
        data = None
        if body is not None:
            data = json.dumps(body).encode()
        req = urllib.request.Request(url, data=data, method=method.upper())
        if data is not None:
            req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        for name, value in (headers or {}).items():
            req.add_header(name, value)
        status, _, raw, _ = self._open(self.direct, req)
        return status, raw

    def app_cookies(self):
        host = (urllib.parse.urlsplit(self.app_url).hostname or "").lower()
        found = []
        for c in self.jar:
            domain = c.domain.lower()
            bare = domain.lstrip(".")
            # http.cookiejar stores a dotless host such as localhost as "localhost.local".
            if bare in (host, host + ".local") or (domain.startswith(".") and host.endswith(domain)):
                found.append(c)
        return found


def form_login(session, args, password):
    status, url, raw, _ = session.get_following(args.form_login)
    password_sent = False
    username_sent = False
    for _ in range(MAX_FORM_STEPS):
        page = parse_page(raw)
        form, kind = classify_form(page, url, args, password_sent)
        if kind is None:
            if not password_sent:
                raise LoginError("no login form found", page_structure(url, page))
            return url, page
        if kind == "password" and password_sent:
            raise LoginError("the login form came back after the password", page_structure(url, page))
        if kind == "username" and username_sent:
            raise LoginError("the username form came back", page_structure(url, page))
        fields = [(i["name"], i["value"]) for i in form["inputs"] if i["name"] and i["type"] == "hidden"]
        if kind in ("password", "username"):
            user = username_input(form, args.username_field)
            if user is not None:
                fields.append((user["name"], args.username))
            username_sent = True
        if kind == "password":
            fields.append((password_input(form, args.password_field)["name"], password))
            password_sent = True
        if form["submit"]:
            fields.append(form["submit"])
        target = urllib.parse.urljoin(url, form["action"] or url)
        if form["method"] == "post":
            status, url, raw, _ = session.post_form_following(target, fields)
        else:
            query = urllib.parse.urlencode(fields)
            status, url, raw, _ = session.get_following(target + ("&" if "?" in target else "?") + query)
    raise LoginError("too many form steps", page_structure(url, parse_page(raw)))


def token_login(session, args, password):
    fields = {args.user_key: args.username, args.password_key: password}
    for item in args.extra:
        key, sep, value = item.partition("=")
        if not sep:
            raise LoginError("--extra needs key=value")
        fields[key] = value
    if args.login_encoding == "json":
        data = json.dumps(fields).encode()
        ctype = "application/json"
    else:
        data = urllib.parse.urlencode(fields).encode()
        ctype = "application/x-www-form-urlencoded"
    req = urllib.request.Request(args.token_login, data=data, method="POST")
    req.add_header("Content-Type", ctype)
    req.add_header("Accept", "application/json")
    status, _, raw, _ = session._open(session.direct, req)
    if not 200 <= status < 300:
        raise LoginError(
            "the login endpoint answered %d" % status,
            ["endpoint: " + safe_url(args.token_login), "body: " + body_preview(raw)],
        )
    if args.token_key:
        try:
            token = dot_get(json.loads(raw.decode("utf-8", "replace")), args.token_key)
        except (ValueError, KeyError, IndexError):
            raise LoginError(
                "no '%s' in the login response" % args.token_key,
                ["shape: " + body_shape(raw)],
            )
        session.headers["Authorization"] = "Bearer " + str(token)


def is_loopback(url):
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host in LOOPBACK_HOSTS or host.endswith(".localhost")


def login(args):
    session = Session(args.app_url, args.api_url, args.http_timeout)
    if args.header_file:
        session.headers.update(read_header_file(args.header_file))
    if args.form_login or args.token_login:
        if not args.username or not args.password_file:
            raise LoginError("--username and --password-file are required for this login")
        password = read_secret_file(args.password_file, "password")
        if args.form_login:
            url, page = form_login(session, args, password)
            if origin(url) != origin(args.app_url):
                raise LoginError(
                    "the login ended outside the application", page_structure(url, page)
                )
        else:
            token_login(session, args, password)
    if args.check_path:
        status, raw = session.request("GET", args.check_path)
        if not 200 <= status < 300:
            raise LoginError(
                "the check request answered %d" % status,
                ["check: GET " + masked_path(args.check_path), failure_body(status, raw)],
            )
    return session


# --- actions --------------------------------------------------------------------------


def set_cookie_header(c):
    parts = ["%s=%s" % (c.name, c.value or ""), "Path=" + (c.path or "/")]
    rest = {k.lower(): v for k, v in c._rest.items()}
    if "httponly" in rest:
        parts.append("HttpOnly")
    keep_secure = c.name.startswith("__Secure-") or c.name.startswith("__Host-")
    same_site = (rest.get("samesite") or "Lax").capitalize()
    if same_site == "None" and not keep_secure:
        same_site = "Lax"
    parts.append("SameSite=" + same_site)
    if keep_secure:
        parts.append("Secure")
    if c.expires:
        parts.append("Max-Age=%d" % max(0, int(c.expires - time.time())))
    return "; ".join(parts)


def action_serve(session, args):
    if "Authorization" in session.headers or args.header_file:
        raise LoginError("serve hands over cookies only; a token or header login has no browser session")
    cookies = session.app_cookies()
    if not cookies:
        raise LoginError("the login gave no cookie for the application host")
    app = urllib.parse.urlsplit(args.app_url)
    host = app.hostname
    token = secrets.token_urlsafe(16)
    redirect = args.redirect or args.app_url
    headers = [set_cookie_header(c) for c in cookies]
    state = {"delivered": False}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if state["delivered"] or self.path != "/" + token:
                self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(302)
            for value in headers:
                self.send_header("Set-Cookie", value)
            self.send_header("Location", redirect)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
            state["delivered"] = True

        def log_message(self, *_):
            pass

    class Server(http.server.HTTPServer):
        address_family = socket.AF_INET6 if host == "::1" else socket.AF_INET

    server = Server(("::1" if host == "::1" else "127.0.0.1", args.port), Handler)
    server.timeout = 0.5
    port = server.server_address[1]
    shown_host = "[::1]" if host == "::1" else host
    say("LOGIN OK user=%s cookies=%s" % (args.username or "-", ",".join(sorted(c.name for c in cookies))))
    say("SERVE http://%s:%d/%s once, timeout %ds, then redirect to %s"
        % (shown_host, port, token, args.timeout, safe_url(redirect)))
    deadline = time.time() + args.timeout
    try:
        while not state["delivered"] and time.time() < deadline:
            server.handle_request()
    finally:
        server.server_close()
    if not state["delivered"]:
        say("NOT DELIVERED: no browser request before the timeout")
        return 3
    say("DELIVERED")
    return 0


VAR_RE = re.compile(r"\{\{(\w+)\}\}")


def substitute(value, variables):
    if isinstance(value, str):
        def repl(m):
            if m.group(1) not in variables:
                raise KeyError(m.group(1))
            return str(variables[m.group(1)])
        return VAR_RE.sub(repl, value)
    if isinstance(value, dict):
        return {k: substitute(v, variables) for k, v in value.items()}
    if isinstance(value, list):
        return [substitute(v, variables) for v in value]
    return value


def load_plan(path):
    steps = []
    # utf-8-sig drops the BOM that Windows PowerShell 5.1 writes.
    with open(path, encoding="utf-8-sig") as fh:
        for number, line in enumerate(fh, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                step = json.loads(line)
            except ValueError:
                raise LoginError("plan line %d is not valid JSON" % number)
            if "db" not in step and ("method" not in step or "path" not in step):
                raise LoginError("plan line %d needs method and path, or db" % number)
            step.setdefault("name", "line %d" % number)
            steps.append(step)
    return steps


# --- async waits (until + poll) -------------------------------------------------------

SAFE_SCALAR_RE = re.compile(r"^[\w.:\-]{0,40}$")
MAX_POLL_SECONDS = 600


def poll_settings(step):
    """(timeout, interval) in seconds, or None when the step does not poll."""
    poll = step.get("poll")
    if not poll:
        return None
    timeout = min(float(poll.get("timeout", 30)), MAX_POLL_SECONDS)
    interval = max(float(poll.get("interval", 1)), 0.1)
    return timeout, interval


def until_met(data, until):
    """Checks one condition on a JSON response: {"path": ..., "equals"|"in"|"exists": ...}."""
    try:
        value = dot_get(data, until["path"])
    except (KeyError, IndexError, TypeError):
        return until.get("exists") is False
    if "equals" in until:
        return value == until["equals"]
    if "in" in until:
        return value in until["in"]
    if "exists" in until:
        return bool(until["exists"])
    return False


def until_value(data, path):
    """The value at the until path, for the failure line: a short scalar, or its type only."""
    try:
        value = dot_get(data, path)
    except (KeyError, IndexError, TypeError):
        return "<absent>"
    if SECRET_KEY_RE.search(path):
        return "***"
    if isinstance(value, (int, float, bool)) or (isinstance(value, str) and SAFE_SCALAR_RE.match(value)):
        return str(value)
    return "<%s>" % shape(value)


def http_attempt(session, step, path, body, expect):
    status, raw = session.request(step["method"], path, body)
    ok = status in expect
    data = None
    if ok and (step.get("until") or step.get("capture")):
        try:
            data = json.loads(raw.decode("utf-8", "replace"))
        except ValueError:
            data = None
        if step.get("until") and (data is None or not until_met(data, step["until"])):
            ok = False
    return ok, status, raw, data


# --- read-only database checks --------------------------------------------------------

READ_SQL_RE = re.compile(r"^\s*(select|with|show|explain|values|table)\b", re.I)
WRITE_SQL_RE = re.compile(
    r"\b(insert|update|delete|merge|upsert|replace|drop|alter|create|truncate|rename|grant|revoke"
    r"|copy|call|do|exec|execute|prepare|vacuum|analyze|reindex|cluster|lock|attach|detach|into"
    r"|set|reset|begin|commit|rollback|savepoint|release|listen|notify|load|import|pragma"
    r"|nextval|setval|dblink\w*|lo_\w+|pg_\w*(terminate|cancel|write|reload|rotate)\w*)\b",
    re.I,
)


def read_only_problem(sql):
    """Why a query is refused, or None. The real guard is a read-only database session."""
    text = re.sub(r"--[^\n]*|/\*.*?\*/", " ", sql, flags=re.S)
    text = re.sub(r"'(?:[^']|'')*'", "''", text)
    text = re.sub(r'"(?:[^"]|"")*"', '""', text)
    body = text.strip().rstrip(";").strip()
    if not body:
        return "empty query"
    if ";" in body:
        return "more than one statement"
    if not READ_SQL_RE.match(body):
        return "it does not start with SELECT, WITH, SHOW, EXPLAIN, VALUES or TABLE"
    word = WRITE_SQL_RE.search(body)
    if word:
        return "it holds the word %s" % word.group(1).upper()
    return None


def clean_db_text(text):
    text = JWT_RE.sub("***", text)
    text = re.sub(r"://[^/@\s]+@", "://***@", text)
    text = re.sub(r"(?i)\b(password|passwd|pwd)\s*=\s*\S+", r"\1=***", text)
    return text.strip()[:300]


def split_command(command):
    """Splits a command line. POSIX rules drop the backslashes of a Windows path, so Windows
    keeps them and only removes the quotes around a token."""
    if os.name != "nt":
        return shlex.split(command)
    parts = []
    for token in shlex.split(command, posix=False):
        if len(token) > 1 and token[0] == token[-1] and token[0] in "\"'":
            token = token[1:-1]
        parts.append(token)
    return parts


def db_attempt(args, sql, step):
    """Runs the query once. Returns (ok, detail line, failure lines)."""
    try:
        proc = subprocess.run(
            split_command(args.db_command), input=sql + "\n", capture_output=True, text=True,
            timeout=args.db_timeout,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        return False, "DB  not run", ["db command failed: %s" % exc.__class__.__name__]
    if proc.returncode != 0:
        return False, "DB  rc=%d" % proc.returncode, ["db error: " + clean_db_text(proc.stderr or proc.stdout)]
    out = proc.stdout.replace("\r\n", "\n").strip()
    rows = len([line for line in out.split("\n") if line.strip()]) if out else 0
    ok = True
    parts = ["rows=%d" % rows]
    if "expect_rows" in step:
        ok = ok and rows == int(step["expect_rows"])
        parts.append("expect_rows=%s" % step["expect_rows"])
    if "expect_output" in step:
        ok = ok and out == str(step["expect_output"]).strip()
        parts.append("expect_output")
    return ok, "DB  " + " ".join(parts), ([] if ok else ["output: " + clean_db_text(out)])


def run_step(session, args, step, variables, captured):
    """Runs one plan step, with its poll loop. Returns True when the step passes."""
    name = step["name"]
    settings = poll_settings(step)
    deadline = time.time() + settings[0] if settings else 0
    attempts = 0
    if "db" in step:
        try:
            sql = substitute(step["db"], variables)
        except KeyError as exc:
            say("FAIL  %s  missing variable %s" % (name, exc.args[0]))
            return False
        if not args.db_command:
            say("FAIL  %s  DB  no --db-command" % name)
            return False
        problem = read_only_problem(sql)
        if problem:
            say("FAIL  %s  DB  refused: not a read-only query (%s)" % (name, problem))
            return False
        while True:
            attempts += 1
            ok, detail, lines = db_attempt(args, sql, step)
            if ok or not settings or time.time() + settings[1] > deadline:
                break
            time.sleep(settings[1])
        suffix = "  attempts=%d" % attempts if settings else ""
        say("%s  %s  %s%s" % ("PASS" if ok else "FAIL", name, detail, suffix))
        for line in lines:
            say("  " + line)
        return ok
    expect = step.get("expect", [200])
    expect = expect if isinstance(expect, list) else [expect]
    try:
        path = substitute(step["path"], variables)
        body = substitute(step.get("body"), variables)
    except KeyError as exc:
        say("FAIL  %s  missing variable %s" % (name, exc.args[0]))
        return False
    while True:
        attempts += 1
        ok, status, raw, data = http_attempt(session, step, path, body, expect)
        if ok or not settings or time.time() + settings[1] > deadline:
            break
        time.sleep(settings[1])
    suffix = "  attempts=%d" % attempts if settings else ""
    say("%s  %s  %s %s  status=%d expect=%s%s" % (
        "PASS" if ok else "FAIL", name, step["method"].upper(), masked_path(path),
        status, ",".join(str(e) for e in expect), suffix))
    if not ok and status in expect and step.get("until"):
        say("  until not met: %s=%s" % (step["until"]["path"], until_value(data, step["until"]["path"])))
        return False
    if ok and step.get("capture"):
        try:
            if data is None:
                raise ValueError("not JSON")
            for var, where in step["capture"].items():
                variables[var] = captured[var] = dot_get(data, where)
                shown = "***" if SECRET_KEY_RE.search(var) else variables[var]
                say("  captured %s=%s" % (var, shown))
        except (ValueError, KeyError, IndexError):
            say("  capture failed: no value at the given path")
            ok = False
    if not ok:
        say("  " + failure_body(status, raw))
    return ok


def action_run(session, args):
    variables = {}
    for item in args.var:
        key, sep, value = item.partition("=")
        if not sep:
            raise LoginError("--var needs key=value")
        variables[key] = value
    captured = {}
    failures = 0
    say("LOGIN OK user=%s" % (args.username or "-"))
    for step in load_plan(args.plan):
        if not run_step(session, args, step, variables, captured):
            failures += 1
            if args.stop_on_fail:
                break
    if args.captures_out:
        with open(args.captures_out, "w", encoding="utf-8") as fh:
            json.dump(captured, fh, indent=2, default=str)
    say("DONE %d failed" % failures)
    return 1 if failures else 0


# --- main -----------------------------------------------------------------------------


def build_parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=["login-check", "serve", "run"])
    p.add_argument("plan", nargs="?", help="JSON Lines plan file for the run action")
    p.add_argument("--app-url", required=True, help="application origin, for example http://localhost:3000")
    p.add_argument("--api-url", help="base URL for API requests (default: --app-url)")
    auth = p.add_mutually_exclusive_group(required=True)
    auth.add_argument("--form-login", metavar="START_URL")
    auth.add_argument("--token-login", metavar="URL")
    auth.add_argument("--header-file", metavar="FILE")
    auth.add_argument("--no-auth", action="store_true")
    p.add_argument("--username")
    p.add_argument("--password-file")
    p.add_argument("--username-field", help="name of the username input, when the guess fails")
    p.add_argument("--password-field", help="name of the password input, when the guess fails")
    p.add_argument("--login-encoding", choices=["json", "form"], default="json")
    p.add_argument("--user-key", default="username")
    p.add_argument("--password-key", default="password")
    p.add_argument("--extra", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--token-key", help="dot path of the token in the login response, for example access_token")
    p.add_argument("--check-path", help="API path that must answer 2xx after the login")
    p.add_argument("--port", type=int, default=0, help="serve: port of the one-shot server (0: a free port)")
    p.add_argument("--redirect", help="serve: where the browser goes after it gets the cookies")
    p.add_argument("--timeout", type=int, default=180, help="serve: seconds to wait for the browser")
    p.add_argument("--var", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--stop-on-fail", action="store_true")
    p.add_argument("--captures-out", metavar="FILE")
    p.add_argument("--http-timeout", type=int, default=20)
    p.add_argument("--db-command", help="run: CLI that reads one SQL query on stdin, in a read-only session")
    p.add_argument("--db-timeout", type=int, default=30, help="run: seconds for one database query")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.action == "serve" and not is_loopback(args.app_url):
            raise LoginError("serve works only on a loopback host (localhost, 127.0.0.1, ::1, *.localhost)")
        if args.action == "run" and not args.plan:
            raise LoginError("run needs a plan file")
        if args.header_file and (args.username or args.password_file):
            raise LoginError("--header-file does not take --username or --password-file")
        session = login(args)
        if args.action == "serve":
            return action_serve(session, args)
        if args.action == "run":
            return action_run(session, args)
        say("LOGIN OK user=%s" % (args.username or "-"))
        return 0
    except LoginError as exc:
        say("FAILED: %s" % exc)
        for line in exc.structure:
            say("  " + line)
        return 2
    except (urllib.error.URLError, socket.timeout, ConnectionError, OSError) as exc:
        reason = getattr(exc, "reason", None)
        say("ERROR: %s %s" % (exc.__class__.__name__, reason.__class__.__name__ if reason else ""))
        return 2
    except Exception as exc:  # noqa: BLE001 - never print a traceback: it can hold values
        say("ERROR: %s" % exc.__class__.__name__)
        return 2


if __name__ == "__main__":
    # A Windows console or pipe can use a code page (cp1252) that cannot print every character.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
