# Diagram tools

The architecture canvas is generated, not drawn by hand. Edit `canvas-gen.py`, then
render and check it before showing anyone.

```sh
P=python3   # any Python with Playwright and Chrome installed
$P docs/design/tools/canvas-gen.py docs/design/suite-architecture.canvas
$P docs/design/tools/canvas-render.py docs/design/suite-architecture.canvas /tmp/canvas.png
```

`canvas-render.py` draws the canvas the way Obsidian does, saves a screenshot, and prints
every edge that crosses a card, every overlapping label, every card whose text overflows,
and every card that straddles a group. The target is `NO PROBLEMS`. Look at the
screenshot too: the checks cannot judge meaning.
