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
4. **The CSS viewport is unknown.** See below. This one reshaped the layout entirely.

## The viewport is not the panel

1366x768 is the panel's physical resolution. What the page receives is whatever the STB
negotiates over HDMI — plausibly 1280x720 — and Android WebView's default layout viewport is
980px unless a viewport meta tag is present. So the CSS viewport could be 1366, 1280, or
980 wide.

**Resolution:** author everything at exactly 1366x768 inside `#stage` and map it with one
transform, `k = min(innerWidth/1366, innerHeight/768)`. 1366x768 and 1280x720 are both 16:9
(1.779 vs 1.778), so a uniform scale fits with no meaningful letterboxing. Design control
stays pixel-exact and the output resolution stops mattering.

**Cost:** at 1280x720, k = 0.9375, so authored 32px renders at 30px — under the floor. Every
authored size at or below `--fs-title` is padded so the effective size still clears its
target. This is why the type scale in the guidelines has two columns.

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

`period` comes from the active view (60000 for the clock — a departure board does not count
seconds, and a minute period is 1440 renders a day instead of 86400). Changing it to 1000
requires touching nothing else.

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
font's `capHeight` / `asc` / `desc` metrics, not nudged until they looked right. A digit's
line box carries 63.1px of dead descender space at 380px, which no amount of eyeballing
would have explained.

What this cannot settle is whether the result is *agreeable* at brightness 50 from four
metres. That needs the wall, and `?dev=1` is how the wall reports back.

## Views, and the data layer that does not exist yet

A registry (`registerView(name, {mount, unmount, render, period})`) and a single
`activate(name)`. v1 registers only `clock`. It costs about fifteen lines and means later
modes don't require restructuring.

When data-driven modes arrive, the pattern is fixed: **a scheduled job normalises everything
into one combined JSON payload and the frontend polls that single URL.** The frontend never
calls a third-party API directly — CORS would break it and keys would sit in client JS.

None of that is built. v1 makes zero network requests after load, and the clock stays
inlined in `index.html` forever because it is the always-available fallback and must have no
load-time dependencies. **Core inline, extensions lazy.**

## Deliberate non-decisions

- **Hosting.** Undecided. `_headers` and `.nojekyll` are present so either Cloudflare Pages
  or GitHub Pages works. Whichever wins, `index.html` needs a short `Cache-Control` or the
  STB can cache it for a year and the daily reload will cheerfully re-render a stale page,
  so pushes never reach the wall.
- **Night dimming.** The `html[data-dim="true"]` hook exists and is respected; nothing sets
  it. When it lands, note that a dim window ending at 08:00 overlaps a light theme starting
  at 07:00 — pick one handover time for both.
- **Remote.** No git remote. Only the work GitHub account is authed locally; this is a
  personal project.

## Known limitation

The page reads the STB's system clock. If the STB boots with no network, Android's clock may
be wrong until NTP syncs, and a confidently wrong clock is worse than a stopped one. Nothing
in the browser can fix this. When the data layer arrives it can carry a trusted timestamp
and store an offset.
