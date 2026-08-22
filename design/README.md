# design

Clock-face explorations. Each artboard is exactly **960×540** — the measured CSS viewport
(DESIGN-GUIDELINES.md §11), so what is on an artboard is literally what the panel receives
at k = 1.000. Every colour is an existing token, so `tools/contrast.py` covers these
unchanged.

`canvas.json` lays them out on two pages.

## Page 1 — Analog

Six dials, exploring the one question a dial raises that digits and words never did: the
markers never move, so they are the first thing this project has drawn that can genuinely
burn in.

| | |
|---|---|
| `Main.dc.html` | **Station** — ring, twelve batons, sixty minute ticks. The most static ink of the set at 3.3% |
| `Marks.dc.html` | twelve batons, no ring, no ticks — 1.0%, and every mark left is one you can resolve at 3.5 m |
| `Quarters.dc.html` | twelve, three, six and nine only — 0.33% |
| `Sector.dc.html` | minutes as a rim arc rather than an angle |
| `Roman.dc.html` | numerals, which cost nothing: I, V and X are already in the 39-glyph subset |
| `Duet.dc.html` | the dial beside the word phrase, not instead of it |
| `Dial.dc.html` | stroke widths and static-ink coverage, in numbers |

Two things the renders killed, recorded so they are not re-tried:

- **Bare hands with no markers at all do not read as a clock.** With no reference the hands
  are a floating chevron, and at 18:40 both sit in one quadrant so there is not even an
  implied axis. `Quarters` is what that became.
- **A filled minute wedge reaches 21% of the panel at :40 and 29% at :55.** Not a burn-in
  problem, since it sweeps hourly — a night-glare one, the same objection that stood against
  the reverse board. `Sector` draws it as a rim arc at 6.9% instead, which also let the hour
  hand stay amber: over a filled wedge it had to be punched out in the ground colour, and
  then it vanished the moment it fell outside the wedge.

Every static mark is `--ink-dim`, never `--ink`: §7 forbids a permanently-maximum-luminance
element, and dial furniture never moves. The hands keep the amber because hands sweep.

## Page 2 — Typographic

The set that produced the face now on the wall.

| | |
|---|---|
| `Words.dc.html` | **shipped** — lives in `public/index.html` now; see §12 |
| `Platform.dc.html` | the four-digit face it replaced (§10) |
| `Stacked.dc.html` | hours over minutes; the biggest figures available |
| `ReverseBoard.dc.html` | digits knocked out of amber. 31% of the panel becomes a bright static field |
| `Signal.dc.html` | asymmetric, anchored lower-left |
| `BoardSlots.dc.html` | clock plus placeholder rows, for when a data layer exists |
| `Tokens.dc.html` | the palette, type scale and the 2px floor as a reference card |

## See also

`../design-colour/` — colour and motion directions, and the finding that the palette was
never as small as these two pages assume.

The seeded canvas (`doorframe-clock-faces.html`, ~2MB of editor payload) is a build
artifact and is gitignored; the artboards are the source.

## Regenerating

`build-artboards.py` is the source; the `.dc.html` files are its output. It lifts the
Archivo subset straight out of `public/index.html`, so the artboards can never drift from
the font the wall actually renders.

```
python3 design/build-artboards.py     # from the repo root
```

A clean run reproduces every committed artboard byte for byte. The seeded canvas
(`doorframe-*.html`, ~2MB of editor payload) is a build artifact and is gitignored.
