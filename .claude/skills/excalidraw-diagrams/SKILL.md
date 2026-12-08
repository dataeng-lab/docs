---
name: excalidraw-diagrams
description: Draw diagrams for the DataEngLab docs as editable .excalidraw.svg files, generated from a short Python script, so they render as plain SVG on the Docusaurus site and can still be opened and edited in Excalidraw. Use this whenever the user wants a diagram, figure, schema, flowchart, architecture picture or illustration in a docs page, wants to replace an ASCII-art diagram, or wants to edit, fix or restyle an existing *.excalidraw.svg, even if they don't say "Excalidraw". Prefer this over the Excalidraw MCP's create_view, which only shows an animation in chat and produces no file.
---

# Excalidraw diagrams for the docs

The diagrams in `docs/**/img/*.excalidraw.svg` are written by a Python script, not exported from the Excalidraw app. Each drawing call in `scripts/lib.py` records the shape twice:

- as a plain SVG element (`<rect>`, `<text>`, `<polyline>`…), which the browser draws, so the image looks clean, uses the site's sans-serif font and needs no JavaScript;
- as an Excalidraw element. `save()` compresses the full scene into the SVG's `<metadata>` the way Excalidraw does, so dropping the file on excalidraw.com opens it for editing.

Exact coordinates make the output reproducible and keep it aligned. Don't use the Excalidraw MCP's `create_view` for docs: it returns no file.

## Workflow

1. **Decide whether a picture helps.** Draw one when the text describes a flow, a structure, or a comparison that's hard to keep in your head. Don't draw one to decorate a page.
2. **Write a diagram script** in the session scratchpad, not in the repo: `d_<name>.py`. Start it like the examples:
   ```python
   import sys; sys.path.insert(0, "<repo>/.claude/skills/excalidraw-diagrams/scripts")
   from lib import *
   ```
   Read one example in `examples/` first. They show the usual patterns: a flow with a loop (`agent_loop.py`), repeated rows (`mcp.py`) and a side-by-side comparison (`filter.py`).
3. **Generate the SVG** straight into the page's `img/` folder:
   `python3 d_<name>.py docs/<section>/img/<name>.excalidraw.svg`
4. **Look at it.** Run `scripts/preview.sh <svg> <scratchpad>`, then open the printed PNG with the Read tool. Check that no text overflows its box, that arrows start and end at box edges, that labels don't overlap lines, and that nothing is cut off at the right or bottom edge. Fix the coordinates and regenerate until it's clean. The width estimate for text is approximate (`0.52 × font size` per character), so check long labels in the preview.
5. **Embed it** in the Markdown with alt text that says what the diagram shows, not "diagram of X":
   ```md
   ![The agent loop: the LLM proposes tool calls, your code runs them and appends the results, until the answer comes back or MAX_STEPS is reached](./img/agent-loop.excalidraw.svg)
   ```
   Put the same description in the `label` argument of `save()`. It becomes the SVG's `aria-label`.
6. **Run `npm run build`** from the repo root to catch broken image paths.

`docs/` is the unreleased version. If the user wants the diagram on the published site, also copy the SVG and the page edit into the current `versioned_docs/version-<x>/` snapshot (see CLAUDE.md).

## The library (`scripts/lib.py`)

Coordinates are in pixels. `save()` adds a 20 px margin around everything, so place the content from `(0, 0)` and pass a width and height that are about 40 px bigger than the content.

| Call | Draws |
|---|---|
| `rect(x, y, w, h, fill=, stroke=, dash=, label=, fs=15, bold=)` | box; `label` is centered and may contain `\n` |
| `diamond(cx, cy, w, h, fill=, label=)` | decision, positioned by its center |
| `ellipse(cx, cy, rx, ry, fill=, stroke=, dash=, opacity=)` / `dot(x, y, fill)` | circle, point |
| `text(x, y, t, fs=14, color=GREY, anchor="start"\|"middle"\|"end", bold=)` | free text; `y` is the top of the first line |
| `arrow([(x1,y1), (x2,y2), ...], color=, dash=)` | polyline ending in an arrowhead; add points for elbows |
| `line([...], color=, sw=, dash=)` | the same without an arrowhead |
| `save(path, W, H, label)` | writes the file; call it once, at the end |

Colors, so every diagram uses the same palette:
- strokes and text: `INK` (default), `GREY`, `MUTED` (notes and captions), `BLUE`, `GREEN`, `RED`, `ORANGE`, `VIOLET`;
- fills: `F_GREY` (neutral or external systems), `F_BLUE`, `F_GREEN` (success, output), `F_RED` (danger, failure), `F_YELLOW` (your code), `F_VIOLET` (the LLM or model), `F_ORANGE`.

## Style that matches the existing diagrams

- About 900–1050 px wide. Boxes use 15 px labels, notes 13 px in `MUTED`.
- Leave 8 px between a box edge and an arrow's start or end, so the arrowhead stays visible.
- Use color for meaning, not decoration: one color per role, kept the same across the page.
- Use a dashed `MUTED` rectangle with a small caption for a boundary such as a loop or a trust zone.
- One or two `MUTED` caption lines under the drawing can carry the takeaway. Keep longer explanations in the page text.

## Editing an existing diagram

Prefer regenerating from its script if the user has it. Otherwise, open the SVG at excalidraw.com, which reads the embedded scene. If neither works, rewrite a script from the SVG: its `<rect>`, `<text>` and `<polyline>` coordinates are the positions to reuse, minus the 20 px translate.
