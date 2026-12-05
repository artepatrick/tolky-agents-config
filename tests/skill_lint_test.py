#!/usr/bin/env python3
"""Tests for tools/skill_lint.py.

Run: python3 tests/skill_lint_test.py

Each case writes a fixture skill folder in a temporary directory, runs the linter on it as a
subprocess, and checks the rules it reports and its exit code. The fixtures live only in the
temporary directory, so no fixture SKILL.md or .mcp.json enters the repo tree. The last case
runs the linter on the real skills of the repo: `--check` must pass there.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LINT = REPO / "tools" / "skill_lint.py"
LINE_RE = re.compile(r"^(.*):(\d+): (error|warning) ([\w-]+): ")

GOOD_DESC = "Lists the open widgets of a project. Use it when the user says \"lista os widgets\" or \"quais widgets\"."
GOOD_BODY = """
# Widgets

Write the report in Portuguese.

## Steps

1. Run the list command. Check that the output has one widget per line:

   ```sh
   widgets list --open
   ```

2. Read the list. Show the widgets to the user.

## Errors

| Problem | Fix |
|---|---|
| The command prints nothing | Run it again with `--all`. |
"""

failures = []
cases = 0


def skill(root, folder, desc=GOOD_DESC, body=GOOD_BODY, name=None, front=None):
    d = Path(root) / folder
    d.mkdir(parents=True, exist_ok=True)
    if front is None:
        front = "---\nname: %s\ndescription: %s\n---\n" % (folder if name is None else name, desc)
    (d / "SKILL.md").write_text(front + body, encoding="utf-8")
    return d


def run(*paths, flags=()):
    p = subprocess.run([sys.executable, "-I", str(LINT)] + list(flags) + [str(x) for x in paths],
                       capture_output=True, text=True)
    found = []
    for line in p.stdout.splitlines():
        m = LINE_RE.match(line)
        if m:
            found.append((m.group(3), m.group(4), int(m.group(2)), m.group(1)))
    return p.returncode, found, p.stdout + p.stderr


def case(name, cond, detail=""):
    global cases
    cases += 1
    if cond:
        print("ok   %s" % name)
    else:
        print("FAIL %s %s" % (name, detail))
        failures.append(name)


def rules(found, severity=None):
    return sorted({r for s, r, _, _ in found if severity is None or s == severity})


def expect_only(label, root, folder, want, severity, **kw):
    """The fixture reports the rule `want` with `severity`, and no other rule."""
    d = skill(root, folder, **kw)
    code, found, out = run(d, flags=("--check",))
    got = rules(found)
    case(label, got == [want] and all(s == severity for s, r, _, _ in found if r == want), "%s\n%s" % (got, out))
    exit_want = 1 if severity == "error" else 0
    case(label + ": --check exits %d" % exit_want, code == exit_want, "exit %d" % code)
    return found


with tempfile.TemporaryDirectory() as tmp:
    # The good fixture passes every check.
    d = skill(tmp, "good")
    code, found, out = run(d, flags=("--check",))
    case("good skill: no finding", found == [] and code == 0, out)

    # Folded description over several lines (`>-`) is parsed as one value.
    d = skill(tmp, "folded", front="---\nname: folded\ndescription: >-\n  Lists the widgets.\n  Use it when the user"
                                   " says \"widgets\".\ndisable-model-invocation: true\n---\n")
    code, found, out = run(d)
    case("folded description: no finding", found == [], out)

    # Frontmatter errors.
    expect_only("no frontmatter", tmp, "nofront", "frontmatter", "error", front="")
    expect_only("missing name", tmp, "noname", "name-missing", "error",
                front="---\ndescription: %s\n---\n" % GOOD_DESC)
    expect_only("missing description", tmp, "nodesc", "description-missing", "error",
                front="---\nname: nodesc\n---\n")
    expect_only("name differs from folder", tmp, "folder-a", "name-folder", "error", name="folder-b")
    expect_only("name format", tmp, "Bad_Name", "name-format", "error")
    found = expect_only("description over 1024 characters", tmp, "hugedesc", "description-size", "error",
                        desc="Use it when the user says widgets. " + "x" * 1030)
    case("description-size points at the description line", any(l == 3 for _, r, l, _ in found), str(found))

    # Description budget and trigger phrases are warnings.
    expect_only("description over 75 words", tmp, "longdesc", "description-words", "warning",
                desc="Use it when the user says widgets. " + "word " * 75)
    expect_only("description without a trigger", tmp, "notrigger", "description-trigger", "warning",
                desc="Lists the open widgets of a project.")

    # Body size: 500 lines pass, 501 lines fail.
    filler = "Text.\n" * (500 - GOOD_BODY.count("\n"))
    d = skill(tmp, "body500", body=GOOD_BODY + filler)
    code, found, out = run(d, flags=("--check",))
    case("body of 500 lines: no body-size", "body-size" not in rules(found) and code == 0, out)
    expect_only("body of 501 lines", tmp, "body501", "body-size", "error", body=GOOD_BODY + filler + "Text.\n")

    # Long fenced block.
    expect_only("fenced block over 60 lines", tmp, "longblock", "long-block", "warning",
                body=GOOD_BODY + "\n```text\n" + "data\n" * 61 + "```\n")

    # Procedures.
    expect_only("procedure with bullets", tmp, "bullets", "procedure-bullets", "warning",
                body=GOOD_BODY.replace("## Errors", "## Steps to finish\n\n- Read the list.\n- Show it.\n\n## Errors"))
    expect_only("step with three sentences", tmp, "threesent", "step-multi-action", "warning",
                body=GOOD_BODY.replace("2. Read the list. Show the widgets to the user.",
                                       "2. Read the list. Sort it. Show the widgets to the user."))
    expect_only("step joined with then", tmp, "then", "step-multi-action", "warning",
                body=GOOD_BODY.replace("2. Read the list. Show the widgets to the user.",
                                       "2. Read the list, then show the widgets to the user."))
    expect_only("step runs a command without a check", tmp, "nocheck", "step-no-check", "warning",
                body=GOOD_BODY.replace("Check that the output has one widget per line:", "Get the widgets:"))
    expect_only("step with an inline command without a check", tmp, "nocheckinline", "step-no-check", "warning",
                body=GOOD_BODY.replace("2. Read the list. Show the widgets to the user.",
                                       "2. Run `git status` in the repo."))

    d = skill(tmp, "pathonly", body=GOOD_BODY.replace("2. Read the list. Show the widgets to the user.",
                                                      "2. Ask the user for the folder, for example `~/Design/refs`."))
    code, found, out = run(d)
    case("a path alone in a step is not a command", found == [], out)
    d = skill(tmp, "scriptname", body=GOOD_BODY.replace("2. Read the list. Show the widgets to the user.",
                                                        "2. Read the list. `check-model.sh` rejects a bad start."))
    code, found, out = run(d)
    case("a bare script name in a step is not a command", found == [], out)
    d = skill(tmp, "quotetable", body=GOOD_BODY + "\n> Map:\n>\n> | Tab | Use |\n> |---|---|\n"
              + "".join("> | t%d | %s |\n" % (i, " ".join(["word"] * 10)) for i in range(5)))
    code, found, out = run(d)
    case("a table inside a blockquote is not prose", found == [], out)

    # Error-recovery section.
    expect_only("commands without an error-recovery section", tmp, "norecovery", "no-recovery", "warning",
                body=GOOD_BODY.split("## Errors")[0])
    d = skill(tmp, "nocommands", body="\n# Notes\n\nWrite the report in Portuguese.\n")
    code, found, out = run(d)
    case("no commands: no recovery section needed", found == [], out)
    d = skill(tmp, "recoveryheading", body=GOOD_BODY.replace("## Errors", "## If a step fails"))
    code, found, out = run(d)
    case("'If a step fails' heading counts as recovery", found == [], out)
    d = skill(tmp, "recoveryfile", body=GOOD_BODY.split("## Errors")[0]
              + "\n## Reference files\n\n| Section | File |\n|---|---|\n| Common errors | `references/common-errors.md` |\n")
    code, found, out = run(d)
    case("a linked errors reference file counts as recovery", found == [], out)

    # ASD-STE100 basics.
    long_sentence = " ".join(["word"] * 25) + " end."
    found = expect_only("sentence over 25 words", tmp, "longsent", "sentence-length", "warning",
                        body=GOOD_BODY + "\n" + long_sentence + "\n")
    case("sentence-length points at its line", any(r == "sentence-length" and l == GOOD_BODY.count("\n") + 6
                                                   for _, r, l, _ in found), str(found))
    d = skill(tmp, "sent25", body=GOOD_BODY + "\n" + " ".join(["word"] * 24) + " end.\n")
    code, found, out = run(d)
    case("sentence of 25 words: no finding", found == [], out)
    d = skill(tmp, "sentcode", body=GOOD_BODY + "\n```text\n" + long_sentence + "\n```\n")
    code, found, out = run(d)
    case("long sentence inside a code block: no finding", found == [], out)
    d = skill(tmp, "sentsplit", body=GOOD_BODY + "\nFirst short sentence here, e.g. this one. Second short one.\n")
    code, found, out = run(d)
    case("e.g. does not split and short sentences pass", found == [], out)
    expect_only("phrasal verb set up", tmp, "setup", "phrasal-verb", "warning",
                body=GOOD_BODY + "\nSet up the widget first.\n")
    expect_only("phrasal verb found out", tmp, "foundout", "phrasal-verb", "warning",
                body=GOOD_BODY + "\nWe found out the cause.\n")
    d = skill(tmp, "setupcode", body=GOOD_BODY + "\nRun `npm run set up` once.\n")
    code, found, out = run(d)
    case("phrasal verb inside inline code: ignored", "phrasal-verb" not in rules(found), out)

    # MCP server definitions inside a skill or plugin folder.
    d = skill(tmp, "mcpfile")
    (d / ".mcp.json").write_text(json.dumps({"mcpServers": {"x": {"command": "x"}}}), encoding="utf-8")
    code, found, out = run(d, flags=("--check",))
    case(".mcp.json in a skill folder: error", rules(found, "error") == ["mcp-server"] and code == 1, out)
    d = skill(tmp, "mcpnested")
    (d / "assets").mkdir()
    (d / "assets" / "config.json").write_text(json.dumps({"mcpServers": {}}), encoding="utf-8")
    (d / "assets" / "data.json").write_text(json.dumps({"rows": [1, 2]}), encoding="utf-8")
    code, found, out = run(d, flags=("--check",))
    mcp = [x for x in found if x[1] == "mcp-server"]
    case("json with mcpServers in a skill subfolder: one error", len(mcp) == 1 and mcp[0][3].endswith("config.json")
         and code == 1, out)
    expect_only("mcpServers in the frontmatter", tmp, "mcpfront", "mcp-server", "error",
                front="---\nname: mcpfront\ndescription: %s\nmcpServers:\n  x: y\n---\n" % GOOD_DESC)
    plugin = Path(tmp) / "plugins" / "demo"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "demo", "mcpServers": {}}),
                                                           encoding="utf-8")
    skill(plugin / "skills", "inner")
    code, found, out = run(plugin, flags=("--check",))
    case("plugin.json with mcpServers: error", rules(found, "error") == ["mcp-server"] and code == 1, out)
    plugin2 = Path(tmp) / "plugins2" / "clean"
    (plugin2 / ".claude-plugin").mkdir(parents=True)
    (plugin2 / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "clean"}), encoding="utf-8")
    skill(plugin2 / "skills", "inner")
    code, found, out = run(plugin2, flags=("--check",))
    case("plugin without MCP: no finding", found == [] and code == 0, out)

    # Report modes.
    d = skill(tmp, "reportmode", desc="Lists the open widgets of a project.")
    code, found, out = run(d)
    case("report mode exits 0 and prints a summary", code == 0 and "skill_lint: 1 skills, 0 errors, 1 warnings" in out,
         out)
    code, _, out = run(d, flags=("--markdown",))
    case("markdown mode prints tables", code == 0 and "| Severity | Rule | Count |" in out
         and "| warning | `description-trigger` | 1 |" in out, out)
    code, found, out = run(Path(tmp) / "nofront", d, flags=("--errors-only",))
    case("--errors-only hides warnings", rules(found) == ["frontmatter"], out)
    code, _, out = run(Path(tmp) / "missing-folder")
    case("unknown path: exit not 0", code != 0 and "no such file or folder" in out, out)

# The real skills of the repo pass --check (warnings are reported, never fatal).
code, found, out = run(flags=("--check",))
case("repo skills: --check exits 0", code == 0 and rules(found, "error") == [], out[-2000:])
owned = len(list(REPO.glob("plugins/*/skills/*/SKILL.md")))
case("repo skills: the scan reads every plugin skill",
     owned > 0 and ("skill_lint: %d skills, 0 errors" % owned) in out, "%d owned\n%s" % (owned, out[-300:]))

print("%d cases, %d failed" % (cases, len(failures)))
sys.exit(1 if failures else 0)
