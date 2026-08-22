# design-colour

Four colour and motion directions, and the palette work that makes them legal. Each
artboard is exactly **960×540** — the measured CSS viewport (DESIGN-GUIDELINES.md §11), so
what is on an artboard is what the panel receives at k = 1.000.

Nothing here has shipped. `public/index.html` is untouched.

| | |
|---|---|
| `Main.dc.html` | **Solar** — the field *is* the clock; its hue walks a 24-hour ramp |
| `Aurora.dc.html` | posterized concentric rings, hard stops, split on a hard vertical edge |
| `Riso.dc.html` | the first bright face — chalk ground, flat spot colours overprinting |
| `Kinetic.dc.html` | Bauhaus blocks with the type set *into* a verified panel |
| `Palette.dc.html` | the computed palette, the 24-hour ramp, and the dead zone |

## What this exploration actually established

The earlier faces were monochrome because I read §4 as forbidding colour. It does not.
§4 says blue **darkens and shifts**, which rules blue out as small text — not as a ground,
and not as a bright hero with margin. It also permits "gradients with genuine range" and
forbids only the slow wash between near-identical values.

There *is* a hard limit, and it is arithmetic rather than taste:

> For any hero to clear the 10:1 glance floor, its ground must sit at
> **luminance ≤ 4.0% or ≥ 51.0%.** Between those, no legal colour reaches 10:1 — a bright
> hero would have to exceed white and a dark one go below black.

That 47-point dead zone is why the shipped tokens are `#0D0B09` (L=0.5%) and `#DCD8D0`
(L=71.7%) with nothing in between. **It constrains luminance only. Hue is free** — any
colour at all is available provided it is very dark or very pale, which is a far larger
palette than amber-on-near-black.

## Rules these four are built on

- **Text only ever sits on a ground whose ratio has been computed.** This is what the first
  pass got wrong three separate ways: a field that animates under fixed type, and headlines
  laid over colour blocks, both drop below the floor for part of their cycle. Every hero
  here either sits on a flat verified panel or animates its colour in lockstep with its
  ground.
- **Hard stops, never soft tails.** A soft radial gradient is a slow wash between
  near-identical values in its outer reaches — the one gradient shape §4 names as banding on
  this 6-bit + FRC panel. Posterizing removes the failure mode and is the stronger look.
- **Overprints are pre-mixed flat colours, never alpha.** Alpha blending generates exactly
  those mid-tone washes. Discrete overprint colours give the risograph look for free.
- **Motion is burn-in positive.** §7 fears a pixel holding one value; a field that is always
  changing is better for the panel than the static dark one currently on the wall.

`tools/contrast.py` covers the shipped tokens. The palette here is verified by the
generator that emits these files, which refuses to write a ramp step that clears neither
hero at 10:1.

`canvas.json` lays the artboards out. The seeded canvas (`doorframe-colour.html`, ~2MB of
editor payload) is a build artifact and is gitignored; the artboards are the source.

## Regenerating

`build-artboards.py` is the source; the `.dc.html` files are its output. It lifts the
Archivo subset straight out of `public/index.html`, so the artboards can never drift from
the font the wall actually renders.

```
python3 design-colour/build-artboards.py     # from the repo root
```

A clean run reproduces every committed artboard byte for byte. The seeded canvas
(`doorframe-*.html`, ~2MB of editor payload) is a build artifact and is gitignored.
