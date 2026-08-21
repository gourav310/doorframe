# design

Artboards for the clock-face exploration that chose the shipped face. Each is exactly
**960×540** — the measured CSS viewport (DESIGN-GUIDELINES.md §11), so what is on an
artboard is literally what the panel receives at k = 1.000.

`Words.dc.html` is the one that shipped; it lives in `public/index.html` now and the
artboard is the record of the direction, not the implementation. The other five are the
alternatives it was chosen against and ship nothing.

| | |
|---|---|
| `Main.dc.html` | "Platform" — the four-digit face this replaced (§10) |
| `Words.dc.html` | **shipped** — see §12 |
| `Stacked.dc.html` | hours over minutes; biggest figures available |
| `ReverseBoard.dc.html` | digits knocked out of amber. 31% of the panel becomes a bright static field — the worst burn-in shape §7 knows |
| `Signal.dc.html` | asymmetric, anchored lower-left |
| `BoardSlots.dc.html` | clock plus placeholder rows, for when a data layer exists |
| `Tokens.dc.html` | the palette, type scale and the 2px floor as a reference card |

Every colour is an existing token — no new hex was introduced, so `tools/contrast.py`
covers these unchanged.

`canvas.json` lays them out. The seeded canvas (`doorframe-clock-faces.html`, ~2MB of
editor payload) is a build artifact and is gitignored; the artboards are the source.
