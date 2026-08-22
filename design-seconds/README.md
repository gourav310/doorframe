# design-seconds

Seconds, added to the three faces that survived review: **Marks**, **Reverse board** and
**Kinetic**. Nothing here has shipped; `public/index.html` is untouched.

Each artboard is exactly **960×540** — the measured CSS viewport (DESIGN-GUIDELINES.md
§11), so what is on an artboard is what the panel receives at k = 1.000. The instant is
**18:42:23** throughout, not :32 — at :32 the second hand lands 9° off the hour hand, which
is the one pose a dial must not be judged in.

## Three answers, not one

Seconds are not a free addition on this hardware. They decide the render period, they add
ink, and on the reverse board they decide how much of the panel is a bright field at night.
So each face gets the same three answers:

| | |
|---|---|
| **number** | seconds you can read |
| **orbit** | seconds as a position, no digits |
| **motion** | seconds as change alone, nothing added to the composition |

### Marks

| | |
|---|---|
| `MarksHand.dc.html` | full-length `--ink-dim` second hand from the centre |
| `MarksOrbit.dc.html` | a thirteenth baton travelling the rim; the centre is left alone |
| `MarksArc.dc.html` | a rim arc filling over the minute — a quantity, not an angle |

### Reverse board

Measured, because this is the face where seconds cost brightness. The four amber blocks
already put **31.1%** of the panel at maximum luminance:

| | bright field | |
|---|---|---|
| (today, no seconds) | 31.1% | the face as reviewed |
| `BoardBlocks.dc.html` | **36.2%** | seconds get their own flaps and their own fold |
| `BoardOutline.dc.html` | **32.6%** | seconds are amber type on the ground — the inversion inverted |
| `BoardRail.dc.html` | **31.7%** | no digits; a sixty-cell rail fills one cell a second |

`BoardBlocks` is the literal answer and the expensive one — it adds 5.1 points of bright
field to the face whose brightness was already the standing objection. `BoardRail` adds
0.6, and none of it is static: the lit run sweeps the full width every minute.

### Kinetic

| | |
|---|---|
| `KineticCount.dc.html` | seconds inside the lime panel; the hour drops 112px → 92px to pay for them |
| `KineticSweep.dc.html` | panel stays at HH:MM, the dial takes the seconds in rose |
| `KineticPulse.dc.html` | no seconds anywhere — the blocks step once a second instead of once a minute |

`KineticCount` is where the set's own rule bites: type must sit **inside** a verified flat
panel, so the seconds cannot simply be appended — a glyph crossing onto the violet ground
is an unverified pair. The hour pays for the seconds in size.

## What each answer costs at runtime

This is the part that decides more than the look does.

- **Digits that count** (`BoardBlocks`, `BoardOutline`, `KineticCount`) need a **1 Hz
  render**. The shipped page renders once a minute and hangs liveness on a CSS
  duty-cycle; a counting seconds display replaces that with sixty renders a minute, and
  the watchdog period, the tick scheduler and the flap rule ("only a line whose text
  changed animates") all move with it.
- **Everything else is CSS-only.** The hand, the orbit, the arc, the rose sweep and the
  block pulse are all 60-step keyframes with a negative `animation-delay` set once at
  mount — one composite a second, no JS tick at all, exactly like the old separator.
  `BoardRail` is drawn here with its lit run in markup, but it is the same shape: a
  60-step width animation, so it can ship CSS-only too.

Seconds are also **burn-in positive** wherever they move: §7 fears a pixel holding one
value, and every option above changes something every second.

## Regenerating

`build-artboards.py` is the source; the `.dc.html` files are its output. It lifts the
Archivo subset straight out of `public/index.html`, so the artboards can never drift from
the font the wall actually renders. It also refuses to emit a board whose type misses the
10:1 glance floor, and prints the reverse board's bright-field table.

```
python3 design-seconds/build-artboards.py     # from the repo root
```

## Outcome

Three of the nine shipped on 2026-08-22: **MarksArc**, **BoardRail** and **KineticCount**,
as the `arc`, `rail` and `count` faces of `public/index.html` (§13). The word clock was
retired at the same time.

The other six stay here as the record of what they were measured against -- in particular
`BoardBlocks`, the version of the rail idea that costs 5.1 points of bright field instead
of 0.6.
