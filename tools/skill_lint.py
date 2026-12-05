#!/usr/bin/env python3
"""Lint the SKILL.md files of this repo.

Run from the repo root:
    python3 tools/skill_lint.py              # report: every finding, exit 0
    python3 tools/skill_lint.py --check      # exit 1 when a finding is an error
    python3 tools/skill_lint.py --markdown   # the report as Markdown tables
    python3 tools/skill_lint.py <path>...    # lint these SKILL.md files or folders only

With no path, it reads plugins/*/skills/*/SKILL.md, and the plugin folders (a folder with
.claude-plugin/) under plugins/.

Severities:
- error: the skill breaks its loading contract. Frontmatter (name, description), body size,
  and an MCP server definition inside a skill or plugin folder.
- warning: style. Trigger phrases, description budget, procedure form, command checks,
  error-recovery section and the ASD-STE100 basics of rules/CLAUDE.md.
  A warning never changes the exit code.

The linter only reads files. It writes nothing and logs nothing.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Agent Skills spec limits: `name` max 64 characters, `description` max 1024 characters.
NAME_MAX_CHARS = 64
DESCRIPTION_MAX_CHARS = 1024
# The description is the always-loaded part of a skill: the host puts it in every session.
# Uber keeps it near 100 tokens. English prose costs about 1.3 tokens per word, so 75 words
# is about 100 tokens. Portuguese trigger phrases cost more tokens per word, which keeps the
# limit conservative.
DESCRIPTION_MAX_WORDS = 75
# Progressive loading: the host reads the body only when the skill runs, so the body has a
# size budget too. Longer reference material goes to a separate file in the skill folder.
BODY_MAX_LINES = 500
# A fenced block longer than this is reference material: move it to a separate file.
FENCE_MAX_LINES = 60
# ASD-STE100: at most 25 words in a descriptive sentence.
SENTENCE_MAX_WORDS = 25

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
TRIGGER_RE = re.compile(
    r"\buse (it|this skill|this)?\s*(when|whenever|for|to|before|after)\b"
    r"|\btrigger(s|ed)?\b|\bwhen the user\b|\buse when\b",
    re.IGNORECASE,
)
PROCEDURE_HEADING_RE = re.compile(r"\b(steps?|procedure|workflow|how to|passos?)\b", re.IGNORECASE)
RECOVERY_HEADING_RE = re.compile(
    r"\b(errors?|recovery|troubleshoot\w*|problems?|failures?|fails?|falhas?|erros?|problemas?)\b",
    re.IGNORECASE,
)
RECOVERY_TABLE_RE = re.compile(r"^\|\s*(problem|problema|error|erro|symptom|sintoma)\b", re.IGNORECASE)
# A reference file of the skill that holds the recovery section, for example references/common-errors.md.
RECOVERY_FILE_RE = re.compile(r"[\w./-]*(errors?|erros?|troubleshoot\w*|recovery)[\w-]*\.md\b", re.IGNORECASE)
CHECK_WORDS_RE = re.compile(
    r"\b(check|checks|verify|verifies|confirm|confirms|expect|expects|should|exit code|exits?|"
    r"output|prints?|shows?|returns?|result|fails?|passes|succeeds?|success|look for|read the|"
    r"confira|verifique|confirme|deve|saída|retorna|mostra)\b",
    re.IGNORECASE,
)
SHELL_LANGS = {"sh", "bash", "zsh", "shell", "console", "fish"}
COMMANDS = {
    "git", "gh", "orca", "docker", "kubectl", "python", "python3", "pip", "npm", "npx", "node",
    "pnpm", "yarn", "bash", "sh", "zsh", "curl", "jq", "make", "claude", "py", "pwsh", "powershell", "rg", "grep",
    "find", "ls", "cat", "sed", "awk", "brew", "pacman", "psql", "mongosh", "mkdir", "rm", "cp",
    "mv", "chmod", "export", "cd", "open", "uv", "pytest", "jest", "vitest", "turbo", "tmux",
    "systemctl", "launchctl", "defaults", "diskutil", "tmutil", "softwareupdate", "networksetup",
    "security", "spctl", "csrutil", "sudo", "pmset", "top", "ps", "lsof", "du", "df",
}
# Phrasal verbs that ASD-STE100 replaces with one verb (rules/CLAUDE.md names the first two).
PHRASAL_VERBS = [
    (re.compile(r"\bset(s|ting)? up\b", re.IGNORECASE), "set up", "configure"),
    (re.compile(r"\b(find|finds|finding|found) out\b", re.IGNORECASE), "find out", "find"),
    (re.compile(r"\bfigur(e|es|ed|ing) out\b", re.IGNORECASE), "figure out", "find"),
    (re.compile(r"\bcarr(y|ies|ied|ying) out\b", re.IGNORECASE), "carry out", "do"),
    (re.compile(r"\blook(s|ed|ing)? up\b", re.IGNORECASE), "look up", "find"),
    (re.compile(r"\b(come|comes|came|coming) up with\b", re.IGNORECASE), "come up with", "make"),
]

LIST_ITEM_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
NUMBERED_RE = re.compile(r"^(\s*)(\d+)[.)]\s+(.*)$")
FENCE_RE = re.compile(r"^(\s*)(```+|~~~+)\s*([\w+-]*)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$")
INLINE_CODE_RE = re.compile(r"`([^`]*)`")
LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")
SENTENCE_END_RE = re.compile(r"(?<=[.!?])[\"'”)]*\s+(?=[\"'“(\[*_]*[A-ZÀ-Ý0-9])")


class Finding:
    def __init__(self, path, line, severity, rule, message):
        self.path, self.line, self.severity, self.rule, self.message = path, line, severity, rule, message

    def text(self):
        return "%s:%d: %s %s: %s" % (self.path, self.line, self.severity, self.rule, self.message)


def rel(path):
    try:
        return str(Path(path).resolve().relative_to(REPO))
    except ValueError:
        return str(path)


# ---------------------------------------------------------------- frontmatter


def parse_frontmatter(lines):
    """Return (fields, key_lines, body_start) or None when there is no closed block.

    fields maps a top-level key to its value as one string. A folded (`>`, `>-`) or literal
    (`|`, `|-`) block value is joined with spaces; its words are what the host loads.
    """
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None
    fields, key_lines = {}, {}
    i = 1
    while i < end:
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", lines[i])
        if not m:
            i += 1
            continue
        key, value = m.group(1), m.group(2).strip()
        key_lines[key] = i + 1
        i += 1
        if value in ("", ">", ">-", ">+", "|", "|-", "|+"):
            parts = []
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                parts.append(lines[i].strip())
                i += 1
            value = " ".join(p for p in parts if p)
        elif len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[key] = value
    return fields, key_lines, end + 1


def check_frontmatter(path, lines, out):
    parsed = parse_frontmatter(lines)
    if parsed is None:
        out.append(Finding(path, 1, "error", "frontmatter",
                           "no frontmatter block: the file must start with '---', name, description, '---'"))
        return None
    fields, key_lines, body_start = parsed
    folder = Path(path).parent.name
    name = fields.get("name", "")
    if not name:
        out.append(Finding(path, 1, "error", "name-missing", "frontmatter has no `name`"))
    else:
        line = key_lines["name"]
        if not NAME_RE.match(name) or len(name) > NAME_MAX_CHARS:
            out.append(Finding(path, line, "error", "name-format",
                               "`name` must be lowercase words with hyphens, at most %d characters" % NAME_MAX_CHARS))
        if name != folder:
            out.append(Finding(path, line, "error", "name-folder",
                               "`name` is '%s' but the folder is '%s'; the host finds a skill by its folder" % (name, folder)))
    desc = fields.get("description", "")
    if not desc:
        out.append(Finding(path, 1, "error", "description-missing", "frontmatter has no `description`"))
    else:
        line = key_lines["description"]
        if len(desc) > DESCRIPTION_MAX_CHARS:
            out.append(Finding(path, line, "error", "description-size",
                               "description has %d characters; the limit is %d" % (len(desc), DESCRIPTION_MAX_CHARS)))
        words = len(desc.split())
        if words > DESCRIPTION_MAX_WORDS:
            out.append(Finding(path, line, "warning", "description-words",
                               "description has %d words; keep the always-loaded part near %d words (about 100 tokens)"
                               % (words, DESCRIPTION_MAX_WORDS)))
        if not TRIGGER_RE.search(desc):
            out.append(Finding(path, line, "warning", "description-trigger",
                               "description does not say when to use the skill (for example 'Use it when the user says ...')"))
    for key in ("mcpServers", "mcp_servers", "mcp-servers", "mcp"):
        if key in fields:
            out.append(Finding(path, key_lines[key], "error", "mcp-server",
                               "frontmatter defines `%s`; an MCP server in a skill loads its tools before the user types" % key))
    return body_start


# ---------------------------------------------------------------- markdown model


def classify(lines, start):
    """Return a list of (lineno, kind, text, fence_lang) for the body.

    kind is prose, heading, table, html, blank, fence-open, or fence (a line inside a
    fenced block, the closing fence included).
    """
    rows = []
    in_fence, fence_mark, lang = False, "", ""
    for idx in range(start, len(lines)):
        raw = lines[idx]
        n = idx + 1
        m = FENCE_RE.match(raw)
        if in_fence:
            rows.append((n, "fence", raw, lang))
            if m and m.group(2)[0] == fence_mark[0] and len(m.group(2)) >= len(fence_mark) and not m.group(3):
                in_fence = False
            continue
        if m:
            in_fence, fence_mark, lang = True, m.group(2), m.group(3).lower()
            rows.append((n, "fence-open", raw, lang))
            continue
        s = raw.strip()
        # A blockquote line is classified by its content: `> | a | b |` is a table row.
        s = re.sub(r"^(>\s?)+", "", s).strip()
        if not s:
            rows.append((n, "blank", raw, ""))
        elif HEADING_RE.match(s) and not raw.startswith((" ", "\t")):
            rows.append((n, "heading", s, ""))
        elif s.startswith("|"):
            rows.append((n, "table", s, ""))
        elif s.startswith("<"):
            rows.append((n, "html", s, ""))
        else:
            rows.append((n, "prose", raw, ""))
    return rows


def fences(rows):
    """Yield (open_line, lang, body_lines) for each fenced block of rows."""
    i = 0
    while i < len(rows):
        n, kind, _, lang = rows[i]
        if kind == "fence-open":
            body = []
            j = i + 1
            while j < len(rows) and rows[j][1] == "fence":
                body.append(rows[j][2])
                j += 1
            if body and FENCE_RE.match(body[-1]):
                body = body[:-1]
            yield n, lang, body
            i = j
        else:
            i += 1


def is_command(code):
    parts = code.strip().split()
    if parts and parts[0] in ("$", "%"):
        parts = parts[1:]
    # VAR=value cmd ...
    while parts and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", parts[0]):
        parts = parts[1:]
    if not parts:
        return False
    first = parts[0]
    script = first.endswith((".sh", ".py"))
    if len(parts) == 1:
        # A bare name (`gh`, `check-model.sh`, `~/Design/refs`) is a reference, not a run.
        # A script with a path (`scripts/checkup.sh`) is a run.
        return script and "/" in first
    return first in COMMANDS or script or first.startswith(("./", "~/", "$HOME/"))


def fence_is_command(lang, body):
    if lang in SHELL_LANGS:
        return True
    if lang:
        return False
    first = next((b for b in body if b.strip() and not b.strip().startswith("#")), "")
    return is_command(first)


def plain(text):
    """Prose text for word counts: inline code becomes one token, a link keeps its label."""
    text = INLINE_CODE_RE.sub("CODE", text)
    text = LINK_RE.sub(r"\1", text)
    text = re.sub(r"[*_]{1,3}", "", text)
    return text


def paragraphs(rows):
    """Yield lists of (lineno, text) for prose paragraphs. A list item starts a new paragraph."""
    cur = []
    for n, kind, text, _ in rows:
        if kind != "prose":
            if cur:
                yield cur
                cur = []
            continue
        s = text.strip()
        if s.startswith(">"):
            s = s.lstrip("> ")
        m = LIST_ITEM_RE.match(s)
        if m:
            if cur:
                yield cur
            cur = [(n, m.group(3))]
        else:
            cur.append((n, s))
    if cur:
        yield cur


def sentences(para):
    """Split a paragraph, a list of (lineno, text), into a list of (lineno, sentence)."""
    text, starts = "", []
    for n, t in para:
        starts.append((len(text), n))
        text += t + " "
    protected = re.sub(r"\b(e\.g|i\.e|etc|vs|ex|p\.ex)\.", lambda m: m.group(0).replace(".", "\x00"), text)
    pieces, pos = [], 0
    for m in SENTENCE_END_RE.finditer(protected):
        pieces.append((pos, protected[pos:m.start()]))
        pos = m.end()
    pieces.append((pos, protected[pos:]))
    result = []
    for offset, s in pieces:
        s = s.replace("\x00", ".").strip()
        if not s:
            continue
        line = starts[0][1]
        for o, n in starts:
            if o <= offset:
                line = n
        result.append((line, s))
    return result


# ---------------------------------------------------------------- body checks


def check_body(path, lines, body_start, out):
    body_lines = len(lines) - body_start
    if body_lines > BODY_MAX_LINES:
        out.append(Finding(path, body_start + 1, "error", "body-size",
                           "body has %d lines; the limit is %d. Move long references to separate files in the skill folder"
                           % (body_lines, BODY_MAX_LINES)))
    rows = classify(lines, body_start)
    has_command = False
    for open_line, lang, body in fences(rows):
        if len(body) > FENCE_MAX_LINES:
            out.append(Finding(path, open_line, "warning", "long-block",
                               "fenced block has %d lines (over %d); move it to a reference file and link it"
                               % (len(body), FENCE_MAX_LINES)))
        if fence_is_command(lang, body):
            has_command = True
    if not has_command:
        has_command = any(
            kind == "prose" and any(is_command(c) for c in INLINE_CODE_RE.findall(text))
            for _, kind, text, _ in rows
        )

    check_procedures(path, rows, out)
    check_steps(path, rows, out)

    if has_command:
        recovery = any(
            (kind == "heading" and RECOVERY_HEADING_RE.search(text))
            or (kind == "table" and RECOVERY_TABLE_RE.match(text))
            or (kind in ("prose", "table") and RECOVERY_FILE_RE.search(text))
            for _, kind, text, _ in rows
        )
        if not recovery:
            out.append(Finding(path, body_start + 1, "warning", "no-recovery",
                               "the skill runs commands but has no error-recovery section "
                               "(a heading such as '## Errors' with problem -> fix)"))

    for para in paragraphs(rows):
        for line, s in sentences([(n, plain(t)) for n, t in para]):
            words = len(s.split())
            if words > SENTENCE_MAX_WORDS:
                out.append(Finding(path, line, "warning", "sentence-length",
                                   "sentence has %d words (ASD-STE100: at most %d)" % (words, SENTENCE_MAX_WORDS)))
    for n, kind, text, _ in rows:
        if kind not in ("prose", "heading", "table"):
            continue
        t = INLINE_CODE_RE.sub("CODE", text)
        for rx, phrase, word in PHRASAL_VERBS:
            if rx.search(t):
                out.append(Finding(path, n, "warning", "phrasal-verb",
                                   "'%s' is a phrasal verb; ASD-STE100 uses '%s'" % (phrase, word)))


def check_procedures(path, rows, out):
    """Under a procedure heading, the first top-level list must be numbered."""
    for i, (_, kind, text, _) in enumerate(rows):
        if kind != "heading" or not PROCEDURE_HEADING_RE.search(HEADING_RE.match(text).group(1)):
            continue
        for m, k, t, _ in rows[i + 1:]:
            if k == "heading":
                break
            if k != "prose":
                continue
            item = LIST_ITEM_RE.match(t)
            if item and not item.group(1):
                if not item.group(2)[0].isdigit():
                    out.append(Finding(path, m, "warning", "procedure-bullets",
                                       "the list under a procedure heading uses bullets; write the steps as a numbered list"))
                break


def step_extent(rows, i):
    """Rows of the numbered item at rows[i]: its own lines, nested lines, and the fences
    indented under it or placed right after it."""
    indent = len(NUMBERED_RE.match(rows[i][2]).group(1))
    j, last_blank = i + 1, False
    while j < len(rows):
        _, kind, text, _ = rows[j]
        if kind == "heading":
            break
        if kind == "blank":
            last_blank = True
            j += 1
            continue
        lead = len(text) - len(text.lstrip())
        if kind in ("prose", "table", "html") and lead <= indent:
            if last_blank or LIST_ITEM_RE.match(text):
                break
        if kind == "fence-open":
            if lead <= indent and last_blank and rows[j - 2][1] != "prose":
                break
            while j + 1 < len(rows) and rows[j + 1][1] == "fence":
                j += 1
        last_blank = False
        j += 1
    return rows[i:j]


def check_steps(path, rows, out):
    for i, (n, kind, text, _) in enumerate(rows):
        if kind != "prose" or not NUMBERED_RE.match(text):
            continue
        extent = step_extent(rows, i)
        own, prose_text, runs, nested = [], [], False, False
        for m, k, t, _ in extent:
            if k != "prose":
                continue
            if m != n and LIST_ITEM_RE.match(t):
                nested = True
            if not nested:
                own.append((m, NUMBERED_RE.sub(r"\3", t).strip() if m == n else t.strip()))
            prose_text.append(t)
            if any(is_command(c) for c in INLINE_CODE_RE.findall(t)):
                runs = True
        if not runs:
            runs = any(fence_is_command(lang, body) for _, lang, body in fences(extent))
        if runs and not CHECK_WORDS_RE.search(INLINE_CODE_RE.sub(" ", " ".join(prose_text))):
            out.append(Finding(path, n, "warning", "step-no-check",
                               "the step runs a command but does not say how to check its result"))
        own_plain = [(m, plain(t)) for m, t in own]
        count = len(sentences(own_plain)) if own_plain else 0
        first = " ".join(t for _, t in own_plain)
        joined_then = re.search(r"(,|;| and) then\b", first, re.IGNORECASE)
        if count > 2 or joined_then:
            why = "%d sentences" % count if count > 2 else "'then' joins two actions"
            out.append(Finding(path, n, "warning", "step-multi-action",
                               "the step holds more than one action (%s); give each action its own step" % why))


# ---------------------------------------------------------------- MCP in skill or plugin folders


def check_mcp(folder, out):
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
        for f in sorted(files):
            p = Path(root) / f
            if f == ".mcp.json":
                out.append(Finding(rel(p), 1, "error", "mcp-server",
                                   ".mcp.json inside a skill or plugin folder; its servers load tens of thousands "
                                   "of tokens before the user types. Configure MCP servers per machine instead"))
            elif f.endswith(".json"):
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                except (OSError, ValueError, UnicodeDecodeError):
                    continue
                if isinstance(data, dict) and ("mcpServers" in data or "mcp_servers" in data):
                    out.append(Finding(rel(p), 1, "error", "mcp-server",
                                       "%s defines MCP servers inside a skill or plugin folder" % f))


# ---------------------------------------------------------------- discovery and main


def walk_dirs(top):
    for root, dirs, files in os.walk(top):
        dirs[:] = sorted(d for d in dirs if d not in (".git", "node_modules"))
        yield Path(root), dirs, files


def discover(paths):
    """Return (skill_files, plugin_dirs)."""
    skills, plugins = [], []
    if not paths:
        skills = sorted(REPO.glob("plugins/*/skills/*/SKILL.md"))
        for root, dirs, _ in walk_dirs(REPO / "plugins"):
            if ".claude-plugin" in dirs:
                plugins.append(root)
        return skills, plugins
    for raw in paths:
        p = Path(raw)
        if p.is_file():
            skills.append(p)
            continue
        if not p.is_dir():
            raise SystemExit("skill_lint: no such file or folder: %s" % raw)
        for root, dirs, files in walk_dirs(p):
            if "SKILL.md" in files:
                skills.append(root / "SKILL.md")
            if ".claude-plugin" in dirs:
                plugins.append(root)
    return skills, plugins


def lint(paths):
    skills, plugins = discover(paths)
    out, seen = [], []
    for skill in skills:
        path = rel(skill)
        lines = skill.read_text(encoding="utf-8").splitlines()
        body_start = check_frontmatter(path, lines, out)
        check_body(path, lines, body_start if body_start is not None else 0, out)
        folder = skill.parent.resolve()
        if folder not in seen:
            seen.append(folder)
            check_mcp(folder, out)
    for plugin in plugins:
        folder = plugin.resolve()
        if not any(folder == s or s in folder.parents for s in seen):
            seen.append(folder)
            check_mcp(folder, out)
    order = {"error": 0, "warning": 1}
    out.sort(key=lambda f: (f.path, f.line, order[f.severity], f.rule))
    return skills, out


def markdown(skills, findings):
    errors = sum(1 for f in findings if f.severity == "error")
    lines = ["Skills: %d. Errors: %d. Warnings: %d." % (len(skills), errors, len(findings) - errors), ""]
    rules = {}
    for f in findings:
        rules[(f.severity, f.rule)] = rules.get((f.severity, f.rule), 0) + 1
    lines += ["| Severity | Rule | Count |", "|---|---|---|"]
    for (sev, rule), count in sorted(rules.items()):
        lines.append("| %s | `%s` | %d |" % (sev, rule, count))
    lines.append("")
    by_skill = {}
    for f in findings:
        by_skill.setdefault(f.path, []).append(f)
    lines += ["| Skill file | Errors | Warnings | Rules |", "|---|---|---|---|"]
    for s in skills:
        path = rel(s)
        fs = by_skill.get(path, [])
        e = sum(1 for f in fs if f.severity == "error")
        counts = {}
        for f in fs:
            counts[f.rule] = counts.get(f.rule, 0) + 1
        summary = ", ".join("`%s` %d" % (r, c) for r, c in sorted(counts.items())) or "-"
        lines.append("| `%s` | %d | %d | %s |" % (path, e, len(fs) - e, summary))
    lines.append("")
    lines += ["| Location | Severity | Rule | Message |", "|---|---|---|---|"]
    for f in findings:
        lines.append("| `%s:%d` | %s | `%s` | %s |" % (f.path, f.line, f.severity, f.rule, f.message.replace("|", "\\|")))
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint SKILL.md files (frontmatter, size, MCP, procedures, ASD-STE100).")
    ap.add_argument("paths", nargs="*", help="SKILL.md files or folders; default: the skills of this repo")
    ap.add_argument("--check", action="store_true", help="exit 1 when a finding is an error")
    ap.add_argument("--markdown", action="store_true", help="print the report as Markdown tables")
    ap.add_argument("--errors-only", action="store_true", help="print only the errors")
    args = ap.parse_args(argv)
    skills, findings = lint(args.paths)
    if not skills:
        print("skill_lint: no SKILL.md found", file=sys.stderr)
        return 2
    shown = [f for f in findings if f.severity == "error"] if args.errors_only else findings
    if args.markdown:
        sys.stdout.write(markdown(skills, shown))
    else:
        for f in shown:
            print(f.text())
        errors = sum(1 for f in findings if f.severity == "error")
        print("skill_lint: %d skills, %d errors, %d warnings" % (len(skills), errors, len(findings) - errors))
    if args.check and any(f.severity == "error" for f in findings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
