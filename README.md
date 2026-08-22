# doorframe

A wall clock for a repurposed 24" monitor mounted by the flat entrance, driven by a Jio
Fiber STB loading a URL in JioPages. One static page, no build step, no dependencies, no
network needed after load.

v1 is a clock and nothing else. It ships **three faces**, and the control in the corner
cycles them (§13):

| | |
|---|---|
| **Arc** | a dial. Twelve batons, seconds as a rim arc filling over the minute |
| **Rail** | a reverse board. Digits knocked out of amber, seconds as a sixty-cell rail |
| **Count** | Kinetic. Colour blocks and a panel, seconds as digits |

The word clock that shipped first is gone; §12 records what it was and why. None of the
three carries a phrase. The date row stays — it is the one thing on the wall a glance
cannot infer.

```
open index.html            # works from file://
tools/serve.sh             # or over HTTP, which is how localStorage behaves on the wall
```

## URLs

| | |
|---|---|
| `/` | the wall page |
| `/?dev=1` | diagnostics — read this once on the real panel, see below |
| `/?face=arc\|rail\|count` | pick a face (default `arc`) |
| `/?theme=light` | light palette |
| `/?theme=dark` | dark palette (the default) |
| `/?theme=auto` | by clock: light 07:00–19:30 |

The URL parameter is still the real remote control: there is no input device at the
display, so changing the STB's homepage URL is how you change anything from elsewhere. Two
controls now sit on the page as well, bottom-right on every face and deliberately tiny — a
half-filled disc for the theme, three cells for the face. A choice made with either
persists in `localStorage`; the URL always overrides it.

## Read `?dev=1` on the wall first

Three things about the hardware are unknown and cannot be settled from a laptop. Load
`?dev=1` on the actual display, photograph it from where you normally stand, and they are
all answered at once:

- `vp` / `render` — the CSS viewport and what the browser actually renders. **Measured:
  960x540 at dpr 2**, so it renders 1920x1080 and the STB then downscales that to its 720p
  HDMI output. Both numbers are real; only ~1280 pixels of detail reach the panel.
- `apparent` — cap height in **millimetres and arc-minutes**, which is what legibility
  actually depends on. Target is 20' at the distance something must be read from. A pixel
  count means nothing without knowing the viewport width; reporting pixels against a fixed
  floor produced a false alarm on the real hardware.
- `chrome` — **measured 136.0.7103.125.** Not the old engine the brief assumed.
- The **1px / 2px / 3px stripe blocks**. Whichever reads as flat grey on the wall is below
  the real resolution limit. Design above it.
- The **amber frame** at the true viewport edge. **Measured: no clipping, so no overscan.**

Automatic reloads are suppressed while `dev=1`, so a soak test needs the plain URL.

## How it stays alive

A stopped clock in a hallway is worse than no clock, so this is the part that matters.

- **No accumulated ticks.** Every render reads `new Date()` fresh and the next tick is
  scheduled against the wall clock, so multi-day drift is structurally impossible rather
  than merely unlikely. A throttled or suspended timer self-corrects on the next tick.
- **A watchdog** restarts the loop if it has gone quiet past its own period, and
  `visibilitychange` / `focus` / `pageshow` / `online` each force a render.
- **A daily reload at 04:17** clears whatever accumulated, with a 26-hour uptime backstop.
  A dead hour, so it never lands mid-glance.
- **A circuit breaker**, which is the important half: three reloads inside fifteen minutes
  disables automatic reloading for an hour. Unguarded reload-on-error turns one persistent
  fault into an infinite reload loop, and the display spends its life on `about:blank`. A
  degraded clock beats a reload loop.
- **Burn-in mitigation** runs on a 24-position drift, one step per minute, inside the safe
  area. Every face also carries seconds, which means something on the panel changes every
  second — §7 fears a pixel holding one value, so seconds are burn-in positive rather than a
  cost. The two corner controls are the only static ink that never moves, which is why they
  are drawn in the dimmest token there is. See §7 and §13.
- **No network at all** is a supported state. Nothing is fetched after load.

Known and accepted: the page reads the STB's system clock. If the STB boots with no
network, Android's clock may be wrong until NTP syncs, and a confidently wrong clock is
worse than a stopped one. Nothing in the browser can fix that.

## Exercising the failure paths

`window.doorframe` exists for this. Nothing on the page reads it.

```js
// watchdog: starve the loop, then watch state.recoveries go up within 5s
doorframe.state.lastRender = 0

// circuit breaker: seed three recent reloads, then confirm it declines
doorframe.store.set('reloads', JSON.stringify([Date.now(), Date.now(), Date.now()]))
doorframe.breakerTripped()      // true
doorframe.safeReload('test')    // false -- declined, and it re-arms for +1h

// clear it
doorframe.store.del('reloads'); doorframe.store.del('breakUntil')

// error path: three throws in 60s requests a reload, subject to the breaker
doorframe.noteError(new Error('x'))
```

Test the layout at **960x540** (the real target, k=1.000), **1280x720** and **980x551**.
The last is the no-viewport-meta failure case; it must survive, which proves the fit
transform works rather than merely appearing to. Test all three faces at each: they do not
fail the same way. Rail is the widest (836px of rail against a 932px safe width) and Count
is the one whose type must stay inside its panel.

## Tools

| | |
|---|---|
| `tools/contrast.py` | Computes every token pair against the 7:1 / 10:1 floors, both themes. **Run this before any colour reaches the CSS** — it has already caught four values that failed, including three from the original brief. |
| `tools/serve.sh` | Local HTTP server plus the URLs worth opening. |
| `tools/build-font.sh` | Variable TTF → instanced → subset → woff2 → base64. Only needed if the display face changes. |
| `tools/deploy.sh` | Direct-upload `public/` to Cloudflare Pages. Needs `npx wrangler login` once. |

## Personalising it

`PLACE` near the top of the script is empty. Set it to a string and it appears in amber at
the head of the board row, the way a departure board names its station.

## Files

```
public/index.html      the entire app. Inline CSS + JS, inlined font, one request
public/_headers        Cache-Control: no-cache on index.html, so a deploy reaches the wall
wrangler.jsonc         Cloudflare Pages, direct upload
DESIGN-GUIDELINES.md   the authority. Hardware, type scale, colour, burn-in, §11 what was
                       measured on the real panel, §13 the three faces. Read §11 first
ARCHITECTURE.md        why the code is shaped the way it is
tools/                 contrast checker, dev server, deploy, font pipeline
```

`public/` exists only so `wrangler pages deploy` has a directory containing nothing but the
site — `tools/.venv` is thousands of files and Pages has an upload limit.

One file is deliberate, not lazy. One request means the page either arrives whole or not at
all — there is no state where the markup loads and the stylesheet doesn't, which on this
display would read as a failure. When data-driven modes arrive, *those* become separately
fetched files; the clock stays inlined because it is the always-available fallback.
