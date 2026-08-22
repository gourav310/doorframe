# Architecture

Why the code is shaped this way. The hardware is unusual enough that several of these
decisions look wrong out of context, so the reasoning is recorded rather than inferred.

## Constraints that actually drove the design

Not the whole brief — the four things that changed the structure.

1. **No input device, ever.** Not "we won't build a UI". There is no mouse, keyboard, touch,
   or remote at the display. Every affordance that needs a click is dead weight, and the
   only control surface is the STB's homepage URL. Hence `?theme=`, `?dev=1`.
2. **Never white-screen.** A blank panel in a hallway is a visible failure, so failure
   handling cannot itself be able to blank the page. This is what forces the circuit
   breaker.
3. **No shell access.** No SSH, no devtools, no logs. The only way to learn anything about
   the runtime is to make the page report it and read it off the wall. Hence `?dev=1`, which
   was built before the clock.
4. **The CSS viewport was unknown.** It has since been measured — 960x540 at dpr 2 — but the
   layout is still shaped by having had to survive not knowing. See below.

## The viewport is not the panel

**Measured, and DESIGN-GUIDELINES.md §11 is the authority: the CSS viewport is 960x540 at
dpr 2, with no overscan.** The browser renders 1920x1080 and the STB's scaler squashes that
to a 720p HDMI output, so about 1280 real pixels reach the eye across 960 CSS ones. The
panel's own pixel count never enters the calculation.

Before that was known it could have been 1366, 1280 or 980 wide — the STB negotiates HDMI on
its own, and Android WebView applies a 980px default layout viewport with no viewport meta
tag. The design had to survive all three.

**Resolution:** author everything at exactly 960x540 inside `#stage` and map it with one
transform, `k = min(innerWidth/960, innerHeight/540)`. On this hardware k is exactly 1.000
and the transform is an identity — no fractional font sizes, no scaling artefacts. It stays
because the next cable, box or display mode may report something else, and the layout should
survive that without a rewrite.

**Cost, now paid off:** when the basis was 1366 wide, k = 0.9375 at 1280x720 and every
authored size had to be padded to clear its floor after scaling. Matching the basis to the
measured viewport deleted that whole mechanism, which is why the type scale in the
guidelines no longer has an authored-versus-effective column. Sizes are expressed as
apparent size — millimetres and arc-minutes — because a pixel floor silently means different
physical things at different viewport widths, and that mistake produced a false "below the
floor" alarm on the real hardware.

**Fallback:** the fit is computed in a synchronous `<head>` script and written to three
custom properties, which the CSS consumes with `--k: 1` defaults. If that script never runs,
the stage renders 1:1 — slightly clipped on a 1280px viewport, but content sits inside the
safe area, so it stays readable. Degraded, never blank. Hiding the stage until JS confirms
the fit would have been cleaner and is exactly the wrong trade here: it makes a JS failure
into a blank screen.

## Three transforms, three elements

```
#stage    fit scale + centring    JS, on resize
  #drift  burn-in translate       JS, once per minute
    #safe safe-area inset         CSS, static
      .view
```

Collapsing any two of these makes them silently fight — the fit transform and the drift
translate would overwrite each other on whichever ran last.

## Time is derived, never accumulated

No counter is ever incremented. Every render reads `new Date()`, and the next tick is
scheduled against the wall clock:

```js
var delay = period - (Date.now() % period) + 15;
```

Multi-day drift is therefore structurally impossible rather than merely unlikely, and a
timer the STB throttles or suspends self-corrects on the following tick, because the
displayed value is a function of the clock and not of how many ticks have fired.

`period` comes from the active view, and since §13 that is a real difference rather than a
hook: **Arc and Rail run at 60000, Count runs at 1000.** Arc and Rail keep their seconds in
CSS — a 60-step keyframe phased once at mount with a negative `animation-delay` — so they
render 1440 times a day. Count spells the seconds out and renders 86400 times. That is the
entire cost of digits, and the tick engine absorbs it by reading one number off the active
view.

A CSS animation that the STB suspends resumes wherever it was parked, so a view may expose
`sync()`; the wake hooks call it before kicking the loop, which re-phases the arc and the
rail against the clock.

## The circuit breaker

The load-bearing piece of the resilience story, and the least obvious.

Reload-on-error is the intuitive way to self-heal and it is a white-screen generator: one
persistent fault becomes an infinite reload loop and the display spends its life on
`about:blank` — the single outcome this project cannot have.

So reload timestamps go in `localStorage`; three inside fifteen minutes disables automatic
reloading for an hour and lets the page keep rendering whatever it still can. **A degraded
clock beats a reload loop.**

Two details that matter:

- `safeReload()` returns `false` only when it *declines*, so the caller can re-arm. A
  declined slot that silently never re-armed would lose the daily reload until the next
  power cycle.
- Every `localStorage` access is wrapped in try/catch. Android WebView **throws** when
  storage is disabled rather than returning null, so an unwrapped read takes the page down.

## Contrast is computed, not judged

All development happens on a Retina MacBook. The target is a TN panel, non-HDR, likely
6-bit + FRC, at brightness 50, viewed off-axis from above eye level at 1.5–3.5 m. Nothing
about how a colour looks here predicts how it looks there.

So `tools/contrast.py` is the authority on colour, not a screenshot. It has already caught
four failures — three of them in the original brief's own token table, against floors that
same brief sets. It runs before any hex reaches the CSS.

The same logic applies to geometry: the spacing numbers in the clock are derived from the
font's `capHeight` / `asc` / `desc` metrics, not nudged until they looked right. Type at
this scale carries tens of pixels of dead descender space below the last baseline, which no
amount of eyeballing would have explained — it is why the optical centring is a computed
compromise rather than a value that looked about right. Count inherits the same discipline
from the other direction: its hour is 92px because that is what fits inside the panel
alongside the seconds, and type crossing off the panel onto the ground would be an
unverified pair (§13).

What this cannot settle is whether the result is *agreeable* at brightness 50 from four
metres. That needs the wall, and `?dev=1` is how the wall reports back.

## Views, and the data layer that does not exist yet

A registry (`registerView(name, {mount, unmount, render, period, sync, glance})`) and a
single `activate(name)`. It registers three: `arc`, `rail` and `count` (§13). The registry
predates them by a version — it was fifteen lines written for modes that did not exist yet,
and adding three faces needed no restructuring, only three `registerView` calls and a
control to cycle them.

The face is resolved the way the theme is — URL, then storage, then default — and stamped on
`<html>` **before first paint**, because Count's ground is not `--surface` and a late stamp
would flash the wrong colour across the whole panel.

When data-driven modes arrive, the pattern is fixed: **a scheduled job normalises everything
into one combined JSON payload and the frontend polls that single URL.** The frontend never
calls a third-party API directly — CORS would break it and keys would sit in client JS.

None of that is built. v1 makes zero network requests after load, and the clock stays
inlined in `index.html` forever because it is the always-available fallback and must have no
load-time dependencies. **Core inline, extensions lazy.**

## The font subset is a design constraint, not an asset detail

The Archivo subset is base64-inlined rather than linked, because a linked font fails in
exactly the scenario that matters most — power back, WiFi still down — and returns a
fallback face with a broken layout on the one morning it counts.

Inlining costs a fixed glyph set: **`space 0-9 : A-Z ·`**, 39 glyphs. Anything outside it
silently falls back to Roboto *mid-word*, which reads as a broken font rather than a missing
character. That constraint reaches into the copy — it is why the word clock's exact hour is
bare `SEVEN` rather than `SEVEN O'CLOCK`, there being no apostrophe — so any new string on
this display has to be checked against the subset before it is written, and adding a glyph
means re-running `tools/build-font.sh` against the source TTF. See DESIGN-GUIDELINES.md §12.

## Settled since

- **Hosting: Cloudflare Pages**, direct upload, no git integration and no build step —
  `wrangler.jsonc` and `tools/deploy.sh`. Pages was chosen over Workers Static Assets
  because it honours the `_headers` file, and `_headers` is what carries the load-bearing
  part: `Cache-Control: no-cache` on `index.html`. Without it the STB can cache the page for
  a year, and the daily 04:17 reload will cheerfully re-render the stale copy forever, so a
  push never reaches the wall. `.nojekyll` stays so GitHub Pages remains a fallback.
- **Remote: `github.com/gourav310/doorframe`.**

## Still deliberately not decided

- **Night dimming.** The `html[data-dim="true"]` hook exists and is respected; nothing sets
  it. When it lands, note that a dim window ending at 08:00 overlaps a light theme starting
  at 07:00 — pick one handover time for both.
- **Which face is the one.** Three ship, and the control cycles them. Living with all
  three is the way to find out whether that is the answer or a deferral.

## Known limitation

The page reads the STB's system clock. If the STB boots with no network, Android's clock may
be wrong until NTP syncs, and a confidently wrong clock is worse than a stopped one. Nothing
in the browser can fix this. When the data layer arrives it can carry a trusted timestamp
and store an offset.
