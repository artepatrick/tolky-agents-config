#!/usr/bin/env python3
"""List the external systems in env files without printing a secret.

Usage: env_hosts.py FILE [FILE ...]

For each KEY=VALUE line it prints the key and a safe view of the value:
  - a URL or host:port value: scheme, host and port, plus the database name for a database
    URL (never the user, the password, the query or any other path), plus a hint:
    "local" for a loopback host or a bare service name (a Docker Compose service),
    "remote" for any other host;
  - a short flag value (a number, true/false, or an environment name) for a key that does
    not look secret;
  - otherwise "<set, N chars>", "<set, multi-line>" or "<empty>".

Standard library only. Python 3.9 or later.
"""
import re
import sys
import urllib.parse

SECRET_KEY_RE = re.compile(
    r"pass|secret|token|key|cookie|auth|credential|private|salt|signature|cert|dsn", re.I
)
FLAG_RE = re.compile(r"^(\d{1,6}|true|false|yes|no|on|off|development|production|test|testing|local|staging|dev|prod)$", re.I)
HOST_PORT_RE = re.compile(r"^[A-Za-z0-9.\-]+:\d{1,5}$")
LOOPBACK = {"localhost", "127.0.0.1", "::1", "0.0.0.0", "host.docker.internal"}
LINE_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_.]*)\s*=\s*(.*)$")


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return re.sub(r"\s+#.*$", "", value)


def hint(host):
    host = host.lower()
    if host in LOOPBACK or host.endswith(".localhost") or "." not in host:
        return "local"
    return "remote"


DB_SCHEMES = {"postgres", "postgresql", "mysql", "mariadb", "mongodb", "mongodb+srv", "redis", "rediss", "sqlserver", "mssql"}


def url_view(key, value):
    if HOST_PORT_RE.match(value) and not SECRET_KEY_RE.search(key):
        host = value.rsplit(":", 1)[0]
        return "%s  [%s]" % (value, hint(host))
    if "://" not in value:
        return None
    try:
        parts = urllib.parse.urlsplit(value)
        port = parts.port
    except ValueError:
        return "<url, unparsable>"
    host = parts.hostname or ""
    if not host:
        return None
    shown_host = "[%s]" % host if ":" in host else host
    # Only a database URL shows its first path segment (the database name). Other URLs can
    # carry a token in the path (bot and webhook URLs), so they show no path.
    first = ""
    if parts.scheme.lower() in DB_SCHEMES and parts.path.strip("/"):
        first = "/" + parts.path.strip("/").split("/")[0]
    return "%s://%s%s%s  [%s]" % (parts.scheme, shown_host, ":%d" % port if port else "", first, hint(host))


def view(key, value):
    if not value:
        return "<empty>"
    shown = url_view(key, value)
    if shown:
        return shown
    if not SECRET_KEY_RE.search(key) and FLAG_RE.match(value):
        return value
    return "<set, %d chars>" % len(value)


def main(paths):
    if not paths:
        print(__doc__.strip().splitlines()[2])
        return 2
    status = 0
    for path in paths:
        print("== %s" % path)
        try:
            with open(path, encoding="utf-8-sig", errors="replace") as fh:
                lines = fh.read().splitlines()
        except OSError as exc:
            print("  cannot read (%s)" % exc.__class__.__name__)
            status = 1
            continue
        open_quote = None
        for line in lines:
            if open_quote:
                # Inside a multi-line quoted value (a PEM key, for example): print nothing
                # until the quote closes, because a continuation line can look like KEY=.
                if line.rstrip().endswith(open_quote):
                    open_quote = None
                continue
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            match = LINE_RE.match(line)
            if not match:
                continue
            key, raw = match.group(1), match.group(2).strip()
            if raw[:1] in ("'", '"') and (len(raw) == 1 or not raw.endswith(raw[0])):
                open_quote = raw[0]
                print("  %-40s %s" % (key, "<set, multi-line>"))
                continue
            print("  %-40s %s" % (key, view(key, unquote(raw))))
    return status


if __name__ == "__main__":
    # A Windows console or pipe can use a code page (cp1252) that cannot print every character.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
