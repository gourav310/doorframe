# Design Guidelines — Wall Display Project

Authoritative reference for every page built for this display. Read before designing or
coding. Where these rules conflict with normal web design instinct, **these rules win** —
the target hardware is unusual and most defaults are wrong for it.

> **Read §11 first.** It records what was measured on the actual hardware, and it
> overrides anything earlier that disagrees with it.
>
> Sections 1–5 and 8 are the original brief. §6, §7 and §9 were written during the v1
> architecture pass to close gaps the original referenced but did not define. Anything
> added later is marked **[added]** so the original intent stays legible.

---

## 1. The target

| | |
|---|---|
| Panel | 24" LCD, TN, non-HDR, likely 6-bit + FRC |
| Resolution | **CSS viewport 960×540 at dpr 2** — measured, see §11. Panel is 720p-class |
| Calibration | Factory reset, brightness 50, contrast 50 — treat as final |
| Mount | Wall, near flat entrance, above eye level |
| Viewing distance | 1.5 m – 3.5 m |
| Viewing mode | Glanced at in passing, not read |
| Renderer | Jio Fiber STB (Android TV) → JioPages browser |
| Input devices | None. No mouse, keyboard, touch, or remote in hand |

Two consequences drive everything below: **type must be far larger than feels right on a
laptop**, and **nothing may require interaction**.

---

## 2. Non-negotiables

- Design at exactly **960×540**. Not responsive. One viewport. This is the *measured* CSS
  viewport (§11), not the panel's pixel count — the two are not the same thing here. A scale
  transform is retained for other hardware but is an identity on this STB.
- **Never require** a click, hover, tap, or keypress. No tooltips, no modals, no carousels
  with arrows, no "expand" affordances.
- **Never white-screen.** A blank display in a hallway is a visible failure.
- **No pure white** (`#FFFFFF`) and **no pure black** (`#000000`). Reasons in §4.
- **Nothing whose cap height subtends less than 20 arc-minutes** at the distance it must be
  read from. Expressed in pixels at the current basis: 54px to read at 3.5 m, 24px absolute
  floor. See §3 — the original "32px" was a physical rule in pixel clothing.
- Respect the **safe area**. See §6. Measured on the hardware: **no overscan**, so the inset
  is 1.5%, not 3%.

---

## 3. Typography

### Sizing rationale

Across a 531mm panel, a **960px** CSS viewport makes 1px ≈ **0.5535mm**. For text to be
comfortably legible its cap height should subtend roughly 20 arc-minutes. That gives:

- Readable at 3.5 m → cap 20.4mm → **~54px** font size minimum
- Readable at 1.5 m only → cap 8.7mm → **~24px** font size minimum

Anything under 24px is decorative noise on this screen. Anything under 54px cannot be read
from across the room — so it must never carry information the viewer needs at a glance.

*(The original brief said 72px and 32px. Those were correct for a 1366-wide viewport, which
this is not. The arc-minute targets are the real rule; the pixel figures are just that rule
evaluated at whatever the measured viewport turns out to be.)*

### Scale

**[added] The scale is derived from apparent size, not pixel counts.** At the measured
basis 1 px = 0.5535 mm on the panel, so the two anchors from the rationale above —
20 arc-minutes at 3.5 m and at 1.5 m — fix the whole scale.

| Token | Role | Size | Cap height | At 3.5 m | At 1.5 m |
|---|---|---|---|---|---|
| `--fs-word-hour` | The clock's hour word. Not part of the scale — see §12 | 168px | 64mm | 63′ | 147′ |
| `--fs-word-lead` | Its two lead lines — see §12 | 96px | 36mm | 36′ | 84′ |
| `--fs-hero` | The one thing the page exists to show | 225px | 85mm | 84′ | 196′ |
| `--fs-display` | Secondary large figures | 112px | 43mm | 42′ | 97′ |
| `--fs-title` | Section headings | 72px | 27mm | 27′ | 63′ |
| `--fs-body` | Room-readable — the floor for anything that matters | 54px | 20mm | **20′** | 47′ |
| `--fs-label` | Eyebrows, units, supporting labels | 32px | 12mm | 12′ | 28′ |
| `--fs-micro` | Absolute floor. Close range only | 24px | 9mm | 9′ | **21′** |

**A pixel floor is meaningless on its own.** The original brief's "nothing below 32px" was a
*physical size* rule wearing pixel clothing — valid only at a 1366-wide viewport. At the
measured 960-wide viewport, CSS pixels are 42% physically larger, so 24px here is bigger
than 32px was ever asking for. The `?dev=1` readout therefore reports **millimetres and
arc-minutes**, not pixels. An earlier version reported pixels against the 32 floor and
raised a false alarm on the real hardware.

There is no longer an authored-versus-effective distinction, because the design basis
matches the measured viewport and `k` is exactly 1.000.

Line height: **0.9–1.0** for hero and display sizes (large type needs tighter leading than
defaults give it), **1.3–1.4** for body and below.

### Weight

Low resolution plus a TN panel viewed off-axis destroys fine strokes. Hairline and light
weights that look elegant in a mockup will shimmer or vanish on the wall.

- Below 72px: weight **500–700** only
- 72px and above: **400–700** acceptable; 400 is the practical floor
- **Never weights 100–300**, at any size
- Avoid condensed and compressed widths — horizontal resolution is the scarce axis
- Avoid fine-serif and didone faces; bracketed or slab serifs are fine if the design calls
  for a serif

### Faces

Roboto is the Android TV system font and is guaranteed present on the STB. Default stack:

```css
font-family: Roboto, "Helvetica Neue", Arial, sans-serif;
```

A self-hosted display face is allowed for hero elements — woff2, self-hosted (**not** the
Google Fonts CDN), with Roboto as fallback and `font-display: swap`. Any custom face must
be verified on the actual STB before it ships; JioPages font loading is untested and a
failed load must degrade gracefully, never blank the text.

**[added]** Prefer base64-inlining the woff2 into the HTML over a separate file request. A
linked font — even self-hosted — fails in exactly the scenario that matters most: power
returns, WiFi has not. That yields a fallback face and a broken layout on the one morning
it counts. Inlined, the font cannot arrive separately from the page. Pipeline in
`tools/build-font.sh`: variable TTF → instanced to static axes (so old Chromium never
needs variable-font support) → subset to the glyphs actually used → woff2 → base64.

### Numerals

Any changing number — clock digits above all — must use tabular figures, or the layout
will jitter every second:

```css
font-variant-numeric: tabular-nums;
font-feature-settings: "tnum" 1;
```

---

## 4. Colour

### Panel behaviour to design around

- **Pure white blooms.** The upper range on this panel is where glare lives, and a bright
  rectangle in a dark hallway at night is unpleasant. Cap the brightest value well below 255.
- **Pure black exposes backlight bleed.** An absolute-black field makes corner unevenness
  visible as grey patches. A slight lift reads as more uniform.
- **6-bit + FRC means banding.** Large subtle gradients show stepped bands and dither
  noise. Use flat fills, or gradients with genuine range — never a slow wash between two
  near-identical values.
- **TN shifts colour with vertical angle**, and the screen is above eye level. Anything
  whose meaning depends on a precise hue is unreliable.
- **Blues darken and shift most.** Saturated blue is the worst choice for text or fine
  detail here. Amber, warm orange, and desaturated green hold up best.

### Tokens

Defined as CSS custom properties on `:root`, overridden under `[data-theme="light"]`.

**Dark theme (default)**

| Token | Value | Use |
|---|---|---|
| `--surface` | `#0D0B09` | Page background |
| `--surface-raised` | `#1A1714` | Cards, panels, subtle separation |
| `--surface-sunken` | `#070605` | Recessed surfaces — the flap tiles. Lifted off pure black |
| `--ink` | `#ECE7E0` | Primary text — this is the "white" |
| `--ink-dim` | `#ABA49B` | Secondary text, labels |
| `--accent` | `#FFB000` | Signal amber. Highlights, live states, the one bright thing |
| `--time` | `#FFB000` | The hero figure. Its own role — see below |
| `--line` | `#2C2823` | Dividers, borders |
| `--tile-edge` | `#3A342C` | Flap tile edges. Static geometry, so held at 1.60:1 per §7 |

**Light theme**

| Token | Value | Use |
|---|---|---|
| `--surface` | `#DCD8D0` | Page background — deliberately dimmed, not paper-bright |
| `--surface-raised` | `#CBC6BC` | |
| `--surface-sunken` | `#CFC9BF` | Recessed surfaces — the flap tiles |
| `--ink` | `#171512` | Primary text |
| `--ink-dim` | `#332D26` | Secondary text, labels |
| `--accent` | `#3B1C00` | Deep burnt umber — the amber taken far enough down to clear 10:1 on a light field |
| `--time` | `#171512` | The hero figure. Ink, not amber — see below |
| `--line` | `#B4AFA4` | |
| `--tile-edge` | `#ADA79C` | Flap tile edges |

The light theme is intentionally darker than a conventional light theme. It is a **daylight
mode, not a bright mode** — the surface value is a dimmed grey-warm, not near-white,
because near-white on this panel in an entrance is glare.

`--accent` is a functional placeholder chosen for panel robustness — signal amber survives
TN shift and low resolution better than almost anything else, and it belongs to the visual
language of departure boards and platform indicators. The design phase may replace it,
provided the replacement is verified on the panel and clears the contrast floor.

**[added] Three values in the original brief failed the floors this same section sets.**
All were found by `tools/contrast.py`, none by eye. Every pair in both tables is
machine-checked; no value here is eyeballed.

| Token | Was | Now | Why |
|---|---|---|---|
| dark `--ink-dim` | `#9AA3AD` | `#A0A6AC` | 6.89:1 on `--surface-raised`, just under the 7:1 floor. Lightened, not darkened — see below. |
| light `--ink-dim` | `#3C4148` | `#2E3238` | 6.05:1 on `--surface-raised`. Darkened to 7.57:1. |
| light `--accent` | `#8A4200` | `#3B1C00` | 5.17:1 on `--surface` against a 10:1 requirement — the worst miss of the three. Now 10.93:1. |

On the dark `--ink-dim`: the instinct is to read a mid-grey failure as "too bright" and
darken it. That is backwards here. `#9AA3AD` sits at **L=36.1%**, already *below* the
forbidden 40–60% band, so its problem was never the band — it was simply short of 7:1.
Darkening lowers contrast and fails harder. The legal window is narrow: **L ≥ 36.7%** to
clear 7:1 on `--surface-raised`, and **L < 40%** to stay out of the band. `#A0A6AC` lands
at L=37.7%, inside that window, at 7.92:1 / 7.17:1.

On the light `--accent`: §4 permits replacing the accent "provided the replacement clears
the contrast floor", and the original did not. Reaching 10:1 against `#DCD8D0` requires
**L ≤ 2.4%**, which takes the amber all the way down to a deep burnt umber. It no longer
reads as amber on a light ground — that is the honest cost of a 10:1 floor against a
mid-light surface, not a stylistic preference.

**On the band rule and hue:** §4's wording is "no mid-**greys** as text", so the check is
gated on chroma. `--accent: #FFB000` sits at L=52.3%, squarely inside 40–60%, and is
**exempt** — with a channel spread of 255 it is a saturated hue, not a grey. The rule is
about greys going mushy in the panel's weak midrange, which a strong amber does not do.
`tools/contrast.py` implements the gate at a max-minus-min channel spread of 40.

**[added] The neutrals are warm-biased, not neutral grey.** The original brief's
neutrals were blue-biased (`#0B0D10`, `#E6E9EC`, `#9AA3AD`, `#262B32`) against an amber
accent, and the two fought. Warming them fixes that — but the load-bearing reason is in
§4 itself: **blues darken and shift most on this TN panel, and warm tones hold up best.**
The prettier choice and the panel-correct choice turn out to be the same choice, which is
why this one was worth making rather than leaving. Every pair was re-verified.

**[added] `--time` is its own role, not a reuse of `--accent`.** The hero figure needs its
own token because amber cannot carry it in both themes: an amber dark enough to clear 10:1
against a mid-light ground is effectively black. So dark uses the amber and light uses ink.
Styling the hero through `--time` means the swap is one token, not a conditional.

**[added] `--surface-sunken` and `--tile-edge`** were added for the flap tiles. The tile is
*recessed* rather than raised specifically so the hero clears its floor: amber on
`--surface-raised` is 9.74:1, which fails the 10:1 glance requirement, while amber on
`--surface-sunken` is 11.05:1. The tile edge is deliberately held near 1.6:1 — it is static
geometry, and §7 forbids bright static hairlines.

### Contrast rules

- **7:1 minimum** for all text against its background, both themes. WCAG's 4.5:1 assumes
  arm's-length reading on a good screen; neither applies here.
- **10:1 or better** for anything that must read at 3.5 m.
- Verify every pair with a contrast checker. **Do not eyeball it on a MacBook.**
- **No mid-greys as text.** The 40–60% luminance band is where this panel is weakest.
- **Colour never carries meaning alone.** Pair every colour signal with a shape, position,
  label, or size difference — TN hue shift plus a glance from four metres away is not a
  reliable channel.

---

## 5. Themes and switching

There is no input device at the display. A visible toggle button is therefore useless in
production — it must be built, but it cannot be the only mechanism.

Implement three layers, in precedence order:

1. **URL parameter** — `?theme=light`, `?theme=dark`, or `?theme=auto`. Highest priority.
   This is the real remote control: change the STB's homepage URL and the theme changes.
2. **Stored choice** — `localStorage`, so a reload doesn't discard a manual selection.
3. **Default** — `dark`. **[added]** The original brief specified automatic-by-clock as the
   default; superseded by explicit decision. By-clock behaviour is still implemented and
   reachable as `?theme=auto` (light 07:00–19:30, dark otherwise).

On-screen toggle renders **only** when `?dev=1` is present. For designing and reviewing on
a laptop; hidden on the wall.

Implementation: `data-theme` attribute on `<html>`, all colours as custom properties, **zero
hardcoded hex outside the token block**. Switching a theme touches exactly one attribute.
Resolution runs in a synchronous inline script in `<head>` so there is no flash of the
wrong theme before first paint.

### Night dimming — separate from theme

Independent of light/dark, dim the whole page overnight:

```css
html[data-dim="true"] { filter: brightness(0.55); }
```

Theme controls **palette**; dim controls **output level**. Don't conflate them.

**[added]** Deferred from v1 by decision. The hook is defined and the attribute is
respected, but nothing sets it automatically yet. When it lands, note that a dim window
ending at 08:00 overlaps a light theme starting at 07:00 — pick one handover time for both
so the display never dims a light theme.

Dark theme as the long-hours default reduces total exposure.

---

## 6. Overscan and the safe area **[added]**

Referenced by §2 but never defined in the original brief. Written here.

The STB is a television device driving a computer monitor. TV output paths sometimes apply
overscan — cropping a few percent off every edge — and whether this particular STB does is
**unknown and not knowable without measuring**.

**Safe area tokens:**

```css
--safe-x: 14px;   /* ≈1.5% of 960 */
--safe-y: 8px;    /* ≈1.5% of 540 */
```

**Measured: there is no overscan.** The `?dev=1` frame was fully visible on all four edges
on the real panel, so the original 3% guess was doubled what it needed to be. 1.5% remains
only to contain the burn-in drift.

**Rules:**

- All content lives inside the safe rect. Nothing that carries meaning touches the outer edge.
- The §7 burn-in drift budget is contained *within* the safe area, not added on top of it.
- Full-bleed backgrounds may extend to the true edge. Only content is inset.

**How it got measured:** `?dev=1` draws a frame at the true viewport edge and a second at
the safe rect. On the wall both were fully visible on all four edges, so there is no
overscan and the inset was reduced from 3% to 1.5%. Re-run this check if the STB, cable or
display mode ever changes.

---

## 7. Burn-in **[added]**

A clock is close to the worst case for burn-in: most pixels never change, and the ones that
do change slowly. Mitigation is structural, not optional.

- **Positional drift.** The whole composition translates on a slow cycle — a 24-position
  elliptical walk, ±10px horizontal and ±6px vertical, stepping once per minute, entirely
  inside the safe area. Slow enough to be invisible in passing, large enough that no pixel
  holds the same value for long.
- **No permanently-maximum-luminance element.** Nothing sits at the brightest value in the
  palette indefinitely. If something must always be lit, it gets duty-cycled.
- **Duty-cycle the liveness mark.** A clock's colon is the single most static bright shape on
  the screen. Blinking it halves its exposure and reads as a liveness signal at the same
  time. Driven by a CSS `steps()` keyframe so it costs no JS tick and works even when the
  render period is a full minute.
- **Dark as the long-hours default.** Light type on a dark ground means far fewer lit
  subpixels than the reverse.
- **No static high-contrast hairlines.** A bright 1px line is the worst possible burn-in
  shape — maximum local contrast, zero movement. This is why `--line` is deliberately
  low-contrast; it is not an aesthetic choice.
- **No static full-bleed bright fields.** Large flat bright areas are second-worst.

---

## 8. Browser constraints (JioPages)

**[added] Measured: Chromium 136.0.7103.125.** Not old. This invalidates the original
assumption, and the restrictions below are kept as a *style* choice rather than a
compatibility requirement — everything in the old ban list actually works.

What is still a real rule:

- **No build step, bundler, or framework.** Plain HTML, CSS, JS. This one is about keeping
  the thing maintainable and deployable by `git push`, not about browser support.
- **No subtle gradients.** Still true, and it is a *panel* limit, not an engine limit — see §4.

What is now allowed but unused: `oklch()`, `lab()`, `color-mix()`, `:has()`, container
queries, subgrid, CSS nesting, optional chaining, nullish coalescing. The existing code is
written without them and there is no reason to churn it, but new work need not contort.

**Re-measure before relying on this.** The version came from one reading of `?dev=1` on one
STB; a firmware update could move it in either direction.

**Safe:**

- CSS custom properties, Flexbox, Grid, `transform`, `opacity`
- `localStorage` — **[added]** always wrapped in try/catch; Android WebView throws
  outright when storage is disabled rather than returning null
- `fetch` with try/catch

**[added] Also required, for this renderer specifically:**

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Without it, Android WebView applies a **980px default layout viewport** and every authored
pixel value is wrong by roughly 40%. See §9.

```css
cursor: none;            /* the STB may surface a pointer */
user-select: none;
overflow: hidden;
-webkit-text-size-adjust: 100%;   /* WebView text inflation */
```

Everything ships as static files to GitHub Pages or Cloudflare Pages.

---

## 9. The viewport is not the panel **[added]**

The most consequential unknown in the whole project, and the reason the type scale in §3
has two columns.

**The panel's pixel count is not the CSS viewport.** On this hardware they differ by more
than a scale factor — the STB composes at 1080p and downscales to a 720p HDMI output, while
the browser reports a 960×540 viewport at dpr 2. §11 documents the full chain and is the
authority; read it before changing anything here.

Two things are still required regardless of what the numbers turn out to be:

1. **A viewport meta tag** — `width=device-width, initial-scale=1`. Without it Android
   WebView applies a 980px default layout viewport and every authored pixel is wrong.
2. **A fixed design-size stage, uniformly scaled.** Author at the design size inside
   `#stage`; one transform maps it to whatever arrives:

```js
var k = Math.min(innerWidth / 960, innerHeight / 540);
```

The design size is now 960×540 because that is what was measured, so `k` is exactly 1.000
and the transform is an identity — no fractional font sizes, no scaling artefacts. The
transform stays because the next STB, cable or display mode may report something different,
and the layout should survive that without a rewrite.

**Express sizes as apparent size, not pixels.** A pixel floor silently means different
physical things at different viewport widths — that mistake produced a false "below the
floor" alarm on the real hardware. See §3.

**Transform layering.** Three separate concerns, on three separate elements, because
collapsing them makes them silently fight:

```
#stage    fit scale + centring   (JS, on resize)
  #drift  burn-in translate      (JS, once per minute)
    #safe safe-area inset        (CSS, static)
      .view
```

**Verification.** Test at **960×540** (the real target, k=1.000), at **1280×720**, and at
**980×551**. The last is the no-viewport-meta failure case; the layout must survive it,
which proves the fit transform works rather than merely appearing to.

---

## 10. Visual direction — "Platform" **[added]**

**Superseded as the shipped face by §12 "Words".** Kept in full, and not as history: the
rule it bought — *if a mark depends on a subtle value difference, it does not exist on this
display* — governs §12 and everything after it. The geometry below describes the
four-digit face that is no longer on the wall; the reasoning does not expire with it.

### The idea

The subject is a **threshold object**, not a dashboard. It is read mid-stride, arriving or
leaving, by someone not stopping to look. That framing chooses the vernacular: the
departure board. Sodium amber, a fold running through the figures, a tracked board row
beneath. It is specific to a doorway in a way "dark UI clock" is not.

Amber is not a style choice made twice over. §4 already establishes it as the most
panel-robust hue available, and it is the actual colour of station signage and sodium
lamps. Warm light at an entrance at night is also simply correct.

### Why there are no tiles

An earlier pass drew each digit inside an outlined, recessed tile — a literal flap. It
looked right on a laptop and **would have been invisible on the wall.** The tile edge sat
at 1.60:1 and the fold highlight was 1px, and §7 forbids brightening either, because a
bright static hairline is the worst burn-in shape there is. A TN panel at brightness 50,
viewed off-axis from above eye level, does not render detail at that contrast.

**The rule this produces, which governs every future view:** if a mark depends on a subtle
value difference, it does not exist on this display. Everything must be carried by shape,
scale, or the accent — an 11:1 edge is the only one guaranteed to survive.

So the fold is not drawn *on* the digits. It is cut *out* of them in the ground colour, so
it exists exactly where there is bright amber to interrupt and nowhere else. Which is also
what a real flap board looks like.

### Type

| | |
|---|---|
| Face | Archivo, `wght=800` `wdth=112`, instanced to static axes, subset to 38 glyphs with `tnum` retained, base64-inlined. 3.0 KB |
| Fallback | Roboto. A failed webfont degrades; it never blanks |
| `--fs-clock` | 267px — deliberately exceeds `--fs-hero`. **101mm of cap height, 100′ at 3.5 m** — five times the comfort threshold |
| `--fs-slot` | 188px — Archivo's tabular advance, 0.701em at `--fs-clock` |
| `--fs-boardrow` | 44px, weight 600, `0.34em` tracking, uppercase. cap 17mm, 16′ at 3.5 m — readable from ~2.9 m, right for something not glance-critical |

**Archivo's default figures are proportional** — eight distinct digit widths, `1` at 663
units against `8` at 711. At this size that is ~13px of layout shift every minute. Two defences,
both applied: `tnum` is kept in the subset and requested in CSS, **and** each digit sits in
a fixed-width slot. The slot is what actually guarantees stability, because it holds even
when the webfont never loads and Roboto stands in.

### Geometry — computed, not eyeballed

Every number below is derived from the font metrics (`capHeight 686`, `asc 878`,
`desc -210` at `1000upm`), not adjusted by eye on a laptop.

- **Width.** 4 × 188 + 2 × 6 pair gaps + an 80px separator zone = 844px inside the 932px
  safe width, leaving 88px — clear of the ±10px burn-in drift.
- **The fold** sits on the cap-height centre, not the line-box centre. Digits have no
  descenders, so their ink rides 2.4px high at this size: `top: calc(50% - 5.9px)` for a
  7px fold. The separator squares carry the same −2.4px correction. 7px is also comfortably
  above the ~0.75 CSS px real-resolution limit from §11 — a 1px fold would have smeared.
- **The board row.** The digits' line box holds **44.3px of dead descender space** below the
  baseline, so any nominal gap reads far larger than specified. 18px of box spacing yields
  the intended 73px visual gap.
- **Optical centring.** The group's ink sits 14px below its box centre, so
  `padding-bottom: 28px` lifts it by half that onto the true centre.
- **Tracked text centring.** `letter-spacing` leaves trailing space after the final glyph,
  pushing the row ~19px left. Cancelled with a negative end margin, not `text-indent` —
  `text-indent` shifts the first line right and compounds the error.

### Motion

Two moving things, no more.

- **The separator duty-cycles** on a 2s CSS `steps`-free keyframe, 1 → 0.32 opacity. It is
  the most static bright shape on the screen, so halving its exposure is burn-in
  mitigation; it also carries liveness, which is what permits a one-minute render period.
  CSS-driven, so it costs no JS tick.
- **The changed digit flaps** — a 380ms drop. Only the digit that actually changed animates,
  so a normal minute moves one figure and the top of the hour moves all four. Kept small:
  with no tile to clip against, a large travel reads as a jump.

Under `prefers-reduced-motion` both stop, but the separator parks at 0.62 rather than 1.0 —
burn-in mitigation is not a motion preference.

### Personalisation

`PLACE` in the script is empty by default. Set it to a string and it appears in amber at
the head of the board row, the way a departure board names its station. Nothing is guessed
on the user's behalf.

### What still needs the real panel

Nothing in this section was judged by eye on a Retina display, and the colour decisions
are computed WCAG ratios rather than impressions. But three things genuinely cannot be
settled anywhere except the wall, and `?dev=1` exists to settle them:

1. ~~**Whether the amber is right at brightness 50, off-axis, from 3.5 m.**~~ 10.72:1 is a
   number; agreeable is not. **Settled on the wall — it is right.** §11.
2. ~~Whether Archivo loads in JioPages.~~ **It does** — §11.
3. ~~Whether the viewport is 1366, 1280 or 980 wide, and whether overscan crops.~~
   **960×540 at dpr 2, no overscan** — §11.

---

## 11. Measured on the target hardware **[added]**

From `?dev=1` photographed on the wall. Everything above that contradicts this section is
wrong, and this section wins.

**This hardware combination is FINAL.** Jio Fiber STB + this Foxin panel, 720p output, no
1080p mode available. These are not assumptions to be re-derived or worked around — they
are constants. Design to them and stop proposing hardware changes.

| | |
|---|---|
| CSS viewport | **960 × 540** at dpr 2 (occasionally 962 × 541) |
| Browser render | 1920 × 1080 virtual, downscaled by the STB |
| HDMI output | 1280 × 720. **No 1080p option exists** |
| Engine | Chromium **136.0.7103.125** |
| Design basis | 960 × 540, so **k = 1.000** |
| Minimum feature | **2 CSS px** — measured, see below |
| Overscan | none |

### The scaling chain

The single most misleading thing about this setup is that the STB reports 720p output while
the browser reports a 1920×1080 render surface. Both are true:

```
page CSS viewport      960 x 540      what the code sees
  x devicePixelRatio 2
browser renders at    1920 x 1080     real rendering, real detail
Android composes at   1920 x 1080     the STB's UI surface
  |  hardware scaler
HDMI output           1280 x 720      the STB's maximum. There is no 1080p option
  |  monitor's scaler
panel                 720p-class native grid
```

`devicePixelRatio` is **not** physical pixels per CSS pixel. On Android it is the display
density — Android TV runs its UI at xhdpi, which is dpr 2, tied to the UI surface and not to
the HDMI mode. The box composes at 1080p regardless of output and lets the scaler squash it.

**Consequences that drive design:**

- **About 1280 real pixels reach the eye** across the width, spread over 960 CSS pixels. So
  **1 CSS px ≈ 1.33 real pixels**, and the smallest feature that can survive is ~0.75 CSS px.
- **There are at least two resampling stages** before anything reaches the panel. Any thin
  feature smears. Hairlines, 1px rules and subtle edges do not exist here — this is why §10
  carries no outlines and why the fold is 7px rather than 1px.
- **Chasing pixel alignment is pointless.** Nothing can be made to land on an integer real
  pixel through two scalers. Use thick strokes instead of precise ones.
- **1 CSS px = 0.5535 mm** on a 24" 16:9 panel, which is what §3's scale is derived from.

### Design basis

Authoring happens at **960×540**, matching the measured viewport, so `k` is exactly 1.000
and the fit transform is an identity. The transform is retained so different hardware still
adapts, but on this STB it does nothing — which also means no fractional font sizes.

### Confirmed working

- The inlined Archivo subset **loads in JioPages**. The digits on the wall are Archivo, not
  the Roboto fallback.
- **No overscan.** The `?dev=1` viewport frame was fully visible on all four edges, so the
  safe inset dropped from 3% to 1.5%.
- Clock, drift, theme-by-URL, and the tick engine all ran with `rec0 err0`.

### Nothing is open

Both items that stood open here have since been closed.

- ~~**Whether the light theme is too bright.**~~ **Closed.** It read as near-white in the
  photographs, but both were taken with the diagnostic strip covering half the screen, which
  is exactly the condition §11 warns about below — camera auto-exposure in a dark hallway
  lifts everything. Re-checked on the plain URL: the light theme is correct as specified and
  `--surface` needs no change.
- ~~**Whether the amber is agreeable at brightness 50, off-axis, from 3.5 m.**~~ **Closed.**
  It is. 10.72:1 was the computed number; the wall agrees with it.

The red column below is not an open item either — it is a hardware fact with a decision
already attached.

### The red vertical line is not a problem

There is a persistent red 1px column at roughly 72% of the width, in every theme and every
photograph. It is a panel or signal defect, and no software fixes it.

**It also does not matter.** A 1 CSS px feature subtends:

| distance | apparent width |
|---|---|
| 0.5 m | 3.8′ |
| 1.5 m | 1.3′ |
| 3.5 m | **0.5′** |

Human acuity is about 1 arc-minute. Across the actual 1.5–3.5 m viewing range the line is at
or below the eye's resolution limit — it is invisible from where anyone stands. It looks
glaring in a close-up photograph only because a phone camera out-resolves the eye by a wide
margin.

**Do not redesign around it.** Shifting the composition to dodge one dead column would cost
real layout quality to fix something nobody can see.
### Measured: the real resolution floor is 2 CSS px

The stripe probe settled it. On the wall the **1px block renders *sparser* than the 2px
block** — which is impossible for a 1px period, and is the classic signature of a pattern
beyond the resolution limit aliasing down into a coarser beat frequency. The 2px and 3px
blocks render as clean stripes.

**So: nothing thinner than 2 CSS px.** A 1px rule will not render as a line here; it will
render as an irregular dotted artefact whose spacing depends on where it lands. This is a
hard floor, not a preference, and it is the measured confirmation of what §10 arrived at by
reasoning — the tile edges and the 1px fold highlight could never have worked.

### Measured: the type scale is correct

`?dev=1` reports apparent size directly, and on the wall it reads:

| | cap height | at 3.5 m | verdict |
|---|---|---|---|
| clock | 101mm | 100′ | 5x the 20′ target |
| board row | 17mm | 16′ | readable to ~2.9 m, right for non-critical info |
| `--fs-micro` | 9mm | 21′ at 1.5 m | just over target, as intended |

`k` reads **1.000** — the fit transform is a true identity and there are no fractional font
sizes. One reading came back as `962x541` / `k=1.002`, so the viewport is not perfectly
stable to the pixel; 0.2% is invisible and needs no handling, but do not assume k is
exactly 1 in any calculation.

### What photographs cannot settle

Camera auto-exposure in a dark hallway lifts blacks hard — in the first photograph two
near-blacks differing by 1.5% luminance were clearly separated, which only happens under
heavy exposure boost. **Do not judge luminance or black level from a photo.** Use the photo
for numbers and geometry; use your eyes for brightness.

---

## 12. Visual direction — "Words" **[SUPERSEDED by §13]**

The face that shipped between §10 and §13. It is no longer on the wall, and this section is
kept because the reasoning still holds and the glyph constraint below is still binding.

The clock face of its day, replacing §10's four digits. Same brief, same panel, same rules —
a different answer to what a threshold object should say.

### The idea

§10 established the subject: something read mid-stride, arriving or leaving, by someone not
stopping to look. A word clock takes that further than a departure board does. It tells you
the time the way a person standing in the hall would tell you it, and at this scale the
phrase registers before you have decided to read it.

```
TWENTY          --fs-word-lead   ink-dim
TO              --fs-word-lead   ink-dim
SEVEN ·         --fs-word-hour   time (amber), with the liveness mark
FRI  21 AUG     --fs-boardrow    ink-dim
```

The hour is the only thing at glance scale and the only amber on the page. It is carried by
size, position **and** colour, never by colour alone — §4's rule, and it matters more here
than it did with digits, because the light theme has no amber at all: `--time` is ink there,
so size and position are all that survive the handover.

### The glyph subset is a hard constraint, not a style choice

The inlined Archivo subset is exactly **`space 0-9 : A-Z ·`** — 39 glyphs, verified against
the font that ships in the page. Any other character silently falls back to Roboto
*mid-word*, which on the wall reads as a broken font rather than as a missing character.

This is why every string is uppercase, and why **the exact hour is bare**: there is no
apostrophe, so seven o'clock is rendered `SEVEN` rather than a mis-set `SEVEN OCLOCK`. That
turned out to be the better design anyway — on the hour, the wall simply says the hour.

Anything added to the phrase table must be checked against those 39 glyphs first. Adding a
glyph means re-running `tools/build-font.sh`, which needs the source Archivo TTF.

### Two costs, both accepted

- **It rounds to five minutes.** A word clock that says "eighteen minutes to seven" is not a
  word clock. It cannot answer "am I late", and that is the trade.
- **12-hour, so no AM/PM.** Ambiguous in principle; in a hallway with daylight in it, not in
  practice. The board row can carry `· AM` / `· PM` if this ever bites — the middot is in
  the subset — but nothing is guessed on the reader's behalf until it does.

### Geometry

- **Flush left, not centred.** The phrase changes length every five minutes. Centring would
  swing the whole block sideways on each turn; a flush left edge is the only thing that
  holds still. The empty right half is the composition, not a gap.
- **Width.** The widest phrase is `TWENTY FIVE / PAST / ELEVEN`, measured at **874px against
  the 946px safe edge** — 72px clear, which contains the ±10px burn-in drift with room over.
- **Optical centring is a compromise, not a correction.** A three-line phrase sits ~11px
  high and a bare hour ~10px low, because the lead line's dead ascender space above does not
  balance the row's dead descender space below at both lengths. `padding-bottom: 10px`
  splits it, leaving each about 5px out — 2.8mm on the panel, under an arc-minute at any
  real distance. One value cannot do better and per-length correction is not worth it.

### Where liveness went

§10 hung liveness on the duty-cycled separator squares, which is what permits a one-minute
render period: a stopped clock in a hallway is worse than no clock, so something must
visibly move. The digits took the separator with them, so a **20px amber square** now
duty-cycles on the same 2s keyframe, set after the hour word like a full stop.

It sits *after the word* rather than in a fixed slot, so it travels as the phrase length
changes — strictly better for burn-in than a separator that never moved. Under
`prefers-reduced-motion` it parks at 0.62 rather than 1.0, because burn-in mitigation is not
a motion preference.

The flap is inherited unchanged: only a line whose text actually changed animates, so most
five-minute turns move one line and the top of the hour moves all three.

### What §11 measured, and what changed under it

Nothing in §11 is invalidated — the viewport, the 2 CSS px floor, the absence of overscan
and the arc-minute method all still hold. Only the numbers keyed to the old face move:
§11's "type scale is correct" table reads `clock 101mm / 100′`, which was the 267px digits.
The current face reads **hour 64mm / 63′** and **lead 36mm / 36′** at 3.5 m, both far above
the 20′ target, and `?dev=1` reports them directly.


---

## 13. Three faces **[added]**

The word clock (§12) is gone. The page now ships three faces and a control that cycles them.
The reason is not indecision: a threshold object is looked at several thousand times a week,
and which of these is right is a question the wall answers over months, not one a review
answers in an afternoon.

| | | seconds | render period |
|---|---|---|---|
| **Arc** | dial, twelve batons, no ring | rim arc filling over the minute | 60 s |
| **Rail** | reverse board, digits knocked out of amber | sixty-cell rail under the flaps | 60 s |
| **Count** | Kinetic — colour blocks, type set into a panel | digits | **1 s** |

### Seconds are the whole reason all three exist

None of the three carries the word phrase, because a word clock that shows seconds is not a
word clock. Once seconds are on the table, the face has to be precise, and precision is what
these three do.

**How a face carries its seconds decides what it costs at runtime**, and that is a bigger
consequence than the look:

- **Arc and Rail keep their seconds in CSS** — a 60-step keyframe phased once at mount with a
  negative `animation-delay`. One composite a second, no JS tick, and a render period of
  60000 ms: exactly what the word clock ran at.
- **Count spells the seconds out**, so it renders sixty times a minute. 86400 renders a day
  against 1440. Nothing else in the engine changes — the period is a property of the view —
  but it is the one face that costs a tick.

A CSS animation the STB suspends resumes wherever it was parked, so both CSS faces re-phase
against the clock on every wake hook. Seconds are also **burn-in positive**: §7 fears a pixel
holding one value, and on all three faces something changes every second.

### Measured: what the board's seconds cost in brightness

Rail is the brightest face on the panel and always was — the amber blocks alone are 31.1% of
it at maximum luminance. That is a night-glare cost, not a burn-in one, since the digits
change. Three ways of adding seconds were drawn and measured:

| | bright field | |
|---|---|---|
| no seconds | 31.1% | the face as reviewed |
| seconds as their own flaps | 36.2% | +5.1 points, on the face whose brightness was already the objection |
| seconds as amber type on the ground | 32.6% | +1.5 |
| **the rail** | **31.7%** | **+0.6, and the lit run sweeps the full width every minute** |

The rail ships. `design-seconds/` holds all nine artboards and the generator that measures
them.

### Count does not share a palette between themes, and cannot

Kinetic had no light theme. It cannot be an inversion of the dark one, because §4's dead zone
means a legal light ground has to be pale rather than mid — there is no darkening of violet
that both stays violet and clears the floor.

So the two themes are different palettes on purpose, which is also the cheapest way to find
out which colours survive the wall:

| | ground | panel | blocks |
|---|---|---|---|
| dark | `#120B2A` violet | `#B8E020` lime, ink at 12.28:1 | rose / sky / amber |
| light | `#EDE6D8` chalk | `#6FD6FF` sky, ink at 11.40:1 | oxblood / violet / deep rose |

Type gets the 10:1 glance floor. A hand or a block is a shape and not type, so it gets 3:1 —
and `tools/contrast.py` now checks every one of those pairs in both palettes, plus that no
two hands are the same colour, since hands distinguished by width alone are not
distinguished at 3.5 m.

Count's hour is **92px, not 112px**. That is what the seconds cost: the type must stay inside
the panel, and a glyph crossing onto the ground would be exactly the unverified pair this
face's rule exists to forbid.

### The two controls

There is no input device at the display, so the URL is still the remote (`?face=`, `?theme=`).
The controls are for when you are standing in front of it.

- **Bottom-right on every face**, 14px in from the safe edge. Arc and Rail had that corner
  free; Count's sky block did not, so it moved up 66px. A control that wanders is a control
  you have to hunt for, and these are 20px tall on a wall you stand 3.5 m from.
- **Theme is a half-filled disc, face is three cells with the current one filled.** Both are
  shapes rather than glyphs, because the inlined subset is 39 glyphs and none of them is an
  icon. Three cells rather than a cycle button: a cycle button hides which face is next.
- They are drawn in `--line`, the dimmest token there is, and lift on hover and on keyboard
  focus. Count carries its own pair, because `--line` is a wall token and disappears on
  violet.

They are also **the only static ink on the page that never moves**, which is why they are the
dimmest thing on it. They ride the drift with everything else.

### The face is stamped before first paint

Like the theme, and for a sharper reason: Count's ground is not `--surface`. A face resolved
after first paint would flash the wrong colour across the entire panel, so the head script
resolves `?face=` → stored → `arc` and stamps `data-face` alongside `data-theme`.
