---
name: lesson
description: >-
  Writes one self-contained HTML page in pt-BR that teaches one technical
  concept, to study it alone or to show a topic or decision to the team, from
  a real scenario to the fix, with check questions and sources. Use it when the
  user says "cria uma aula sobre X", "me explica X numa aula", "prepara uma
  explicação para o time sobre X", "me ensina X". Not for recording an agent
  lesson learned.
argument-hint: "<concept> [link, file or pasted material] [--publico eu|time]"
---

# Lesson (HTML aula)

A **lesson** ("aula") is one HTML file that teaches one concept. It starts from the problem that makes the concept necessary. The reader finishes it in one sitting and can then explain the concept in plain words.

The owner uses a lesson in two ways: to study a topic alone, or to show a topic or decision to the team. So every lesson must read well on a shared screen.

Idea and ladder inspired by the `lesson` skill of ganeko-skills (MIT, https://github.com/YudiG12/ganeko-skills). The text, the look and the checker here are our own.

Write the lesson text, the questions to the user and the final reply in Portuguese (pt-BR). Use another language only when the user asks for it.

## Limits

- One concept per lesson. A request with several concepts becomes a numbered series, and the user picks one.
- Every claim traces to a source that you read in this session. Never teach from memory alone.
- The output folder is a machine setting: `"$LESSONS_DIR/<YYYY-MM>-<slug>/"`, with the `lessons` folder of the user's home (`~/lessons`, on Windows `%USERPROFILE%\lessons`) when `LESSONS_DIR` is not set. `<YYYY-MM>` is the month of creation. Never write a lesson inside a repo or inside this skill folder.
- The page is one file: inline CSS, inline SVG, a few lines of vanilla JS. No build step and no framework.
- The page holds no private notes: no personal paths, no secrets, no names of customers, no internal ticket ids. Another person can read every line.

## Audience

The optional `--publico` flag takes `eu` (the default) or `time`. It changes only the tone and the depth of the introduction. The structure, the ladder and the checks stay the same.

| Value | Tone | Introduction |
|---|---|---|
| `eu` | Direct, second person ("você") | Short: the scenario starts at once |
| `time` | Neutral, first person plural ("nós", "a gente") | Longer: it says why the topic matters to the team and what decision or change it supports |

When the user says "para o time", "apresentar", or names a meeting, use `time`.

## Steps

1. **Scope:** name the one concept, the audience and a short `<slug>` (English or Portuguese kebab-case). For a request with several concepts, propose a numbered series and wait for the choice of the user.
2. **Research:** read the material of the user and 1 to 3 primary sources (official docs, the spec, the paper, the post of the author). Note each source with its URL and the claims it supports.
3. **Example:** choose one concrete example with real names and values, and run the whole lesson on it.
4. **Write:** create `<YYYY-MM>-<slug>/lesson.html` from [template.html](template.html), with the structure of the section "Lesson structure" and the look of [STYLE.md](STYLE.md). Expect one file of about 15 to 40 KB.
5. **Check:** run `python -B scripts/check_lesson.py "<folder>/lesson.html"`. Expect `ok` and exit 0; on a failure, fix each listed item and run the check again.
6. **Open:** run `python -m webbrowser -t "file:///<absolute folder>/lesson.html"`. Expect the browser to show the page. It works on Windows, macOS and Linux.
7. **Reply:** in pt-BR, give the path, the concept in one sentence, and the next source to read.

Run the scripts from this skill folder (`${CLAUDE_PLUGIN_ROOT}/skills/lesson`). On Windows, use `py -3` when `python` is not on `PATH`. They only read the lesson file and never write into the skill folder.

## Lesson structure

- **Title and promise:** an `h1` with the concept, and one sentence that says what the reader will be able to do.
- **Map** (`<figure class="map">`): one inline SVG right under the title, with 4 to 7 labelled elements. It shows the world of the concept (a system, a process, a team), and the concept as the piece that it adds.
- **Ladder:** one `<section class="rung">` per rung, in this order:
  1. a real and simple scenario;
  2. what breaks, on the concrete example (names, values, what happens at each step);
  3. why it breaks;
  4. only now, the technical name;
  5. the fix, and which part of the problem each fix removes.
- **Key idea** (`class="key"`): one box with the core idea in one or two sentences.
- **Terms** (`<section id="termos">`): each technical term of the lesson, with a one-line definition of what it IS and `Evite:` for a weaker synonym.
- **Check** (`<section id="perguntas">`): 3 to 5 questions that make the reader apply the concept to a new case, each answer hidden in a `<details>` element.
- **Sources** (`<section id="fontes">`): the primary sources as links, with the claims each one supports, and one source marked "Próximo passo".

A rung gets an SVG diagram when a picture shows it better than prose.

## Feynman technique

- Start each rung with the core idea in one or two plain sentences, then add detail.
- Write for a smart reader who is new to the topic.
- Define each technical term the first time it appears, or use a plain word.
- Give one concrete example or analogy when the idea is not obvious.
- When you cannot explain a step simply, read the source again. If the gap stays, say in the lesson what is still unclear.

## Errors

| Problem | Fix |
|---|---|
| `check_lesson.py` lists a missing section | Add the section with the id or class that the message names |
| `check_lesson.py` finds an external script or stylesheet | Inline it; only the Google Fonts stylesheet is allowed |
| The browser does not open | Give the user the path and ask the user to open it |
| No primary source for a claim | Remove the claim, or say in the lesson that it is not verified |
| The topic is too broad | Propose a numbered series and wait for the choice |

