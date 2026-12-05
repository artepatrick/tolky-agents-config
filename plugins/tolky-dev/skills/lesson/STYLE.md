# Aula style

The look is a quiet technical document in stone neutrals, with no accent color. The values below are its tokens.

Start each lesson from [template.html](template.html). It already holds the tokens, the fonts and the components below.

## File

- One HTML file: inline CSS, inline SVG, a few lines of vanilla JS. It opens offline and prints well.
- Fonts from Google Fonts, with a system fallback so that the page still reads offline: `family=Geist:wght@400;500&family=Geist+Mono:wght@400;500`.
- Light theme is the default. The dark theme comes from `prefers-color-scheme: dark`. `body` always has an explicit background.
- Print: light colors, every `<details>` open (the template opens them on `beforeprint`).

## Tokens

| Token | Light (default) | Dark | Role |
|---|---|---|---|
| `--bg` | `#FAFAF8` | `#141413` | Page background |
| `--bg-raised` | `#F2F1EE` | `#1E1D1B` | Code block, key idea box, diagram node. Never the whole page |
| `--bg-elevated` | `#E8E7E3` | `#292826` | A focused line inside a code block |
| `--ink` | `#1C1B19` | `#F2F1EE` | Main text and titles, the inverted block |
| `--ink-muted` | `#63625E` | `#A3A19B` | Support text, labels, captions (4.5:1). There is no third text tone |
| `--rule` | `rgba(28,27,25,.08)` | `rgba(242,241,238,.08)` | Thin divider (1px) between rows |
| `--rule-strong` | `rgba(28,27,25,.18)` | `rgba(242,241,238,.20)` | Structure: header, table border |
| `--layer-1` to `--layer-4` | stone tones | inverted | Only the four bars of the mark |

Type: Geist 400 and 500 for text, titles and labels. Geist Mono 400 and 500 only for numbers, indexes, data and code (`tabular-nums`). There is no weight 600 or 700.

| Style | Size / line | Weight | Tracking | Use |
|---|---|---|---|---|
| Page title | `clamp(30px, 5vw, 44px)` / 1.1 | 500 | `-0.04em` | `h1` only |
| Section title | 24px / 1.25 | 500 | `-0.015em` | `h2` of a rung |
| Body | 17px / 1.65 | 400 | 0 | Paragraphs |
| Small | 15px / 1.5 | 400 | 0 | Diagram notes, source notes |
| Label | 15px / 1.4 | 500 sans | 0, normal case | Section index, tags, header |
| Code | 14px / 1.6 | 400 mono | 0 | Code and recreated terminal output |

Spacing: 8, 16, 24, 40, 72, 120px. Radius: 14px on a box (key idea, map, diagram node), 8px on a code block, a pill on a status dot. Strokes: 1px for dividers, 2px for arrows. No shadow, no gradient, no texture.

## Layout

- One reading column, max 760px, 16px side gutter on phones. No horizontal scroll.
- Header in label style: series or topic at the left, the date at the right, divider in `--rule-strong`.
- Each rung starts with a label (`01 · Cenário`, `02 · O que quebra`, `03 · Por quê`, `04 · O nome`, `05 · A correção`), then the `h2`.
- Footer: a `--rule` divider, the four-bar mark at the left (inline SVG, `--layer-1` to `--layer-4`, no name), "aula" and the date at the right.
- Shared screen: the page must read well when the owner shows it to the team. Keep each rung short enough to fit about one screen, with its diagram next to its text. The labels of the rungs make the sections easy to point at.

## The highlight without color

There is no accent color. A section has at most one highlight. Use one of these, in this order:

1. **Inverted block:** `--ink` background, `--bg` text. The main node of a diagram, the layer in focus, the critical line, the header of the table that is the decision.
2. **Tone contrast:** the main item in `--ink`, the rest in `--ink-muted`.
3. **Large mono number:** the number dominates by its size.

- A section with no state, alert or data needs no highlight.
- Never on a decoration. The page has no name signature: the footer has only the mark.

## Components

- **Key idea:** `--bg-raised` box with a 14px radius, no border, and the label "Ideia central". One per lesson.
- **Terms:** a bordered table. The term in 500, the definition in body, `Evite:` in `--ink-muted`.
- **Check:** each question is a `<details>` with a 1px `--rule-strong` border. The `<summary>` holds the question; the body holds the answer and the reason.
- **Code:** `--bg-raised` block, radius 8px, no border, a tab with the file name in mono at the left.
- **Status dot:** a 10px circle in `--ink` and a label.
- Bold sparingly: 500 for titles, terms and labels.
- Text only where the drawing cannot say it. No eyebrow, no emoji, no em dash, no coach tone.

## Diagrams

- Inline SVG drawn for the example of this lesson, with its names and values. Labels sit inside the boxes, and arrows never cross a box.
- Node: a `--bg-raised` rectangle with a 14px radius and no border, a mono index on top, the name under it. Arrow: a 2px solid line with a filled head, in `--ink`.
- A request or data that goes out: solid `--ink` arrow. A result that comes back: dashed `--ink-muted` arrow. An error, an attack or the concept in focus: the inverted node (`--ink` fill, `--bg` index and label). Draw the index after the rectangle, so that the fill does not hide it. Use the same meaning in every diagram.
- In the map, the concept is the one inverted node. Everything else stays on `--bg-raised`.
- Use `currentColor` and CSS variables inside the SVG, so that the diagram follows the theme.
- Give each SVG a `<title>` and `role="img"`, and a `viewBox` so that it scales to the column.

## Numbers and text

- Decimal comma (0,3%), a space before a unit (30 s, 4 ms), `×` for a comparison, `→` for before and after.
- Short sentences, one idea per sentence. Portuguese (pt-BR) by default.
