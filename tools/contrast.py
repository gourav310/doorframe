#!/usr/bin/env python3
"""Verify the doorframe colour tokens against the DESIGN-GUIDELINES.md contrast floors.

The panel is a TN LCD viewed off-axis at 1.5-3.5 m, so the floors are far above WCAG:
  7:1   every text/background pair
  10:1  anything that must read at 3.5 m (hero figures, the accent)

Also flags text tokens sitting in the 40-60% relative-luminance band, which §4 forbids
outright -- that is where this panel is weakest. §4 says "no mid-GREYS as text", so the
band check is gated on chroma: a saturated hue like the amber accent is exempt, because
what the rule is really about is greys going mushy in the panel's weak midrange.

Usage:  python3 tools/contrast.py          (exit 1 if anything fails)
"""

import sys

DARK = {
    "surface":        "#0D0B09",
    "surface-raised": "#1A1714",
    "surface-sunken": "#070605",
    "tile-edge":      "#3A342C",
    "time":           "#FFB000",
    "ink":            "#ECE7E0",
    "ink-dim":        "#ABA49B",
    "accent":         "#FFB000",
    "line":           "#2C2823",
}

LIGHT = {
    "surface":        "#DCD8D0",
    "surface-raised": "#CBC6BC",
    "surface-sunken": "#CFC9BF",
    "tile-edge":      "#ADA79C",
    "time":           "#171512",
    "ink":            "#171512",
    "ink-dim":        "#332D26",
    "accent":         "#3B1C00",
    "line":           "#B4AFA4",
}

# (foreground, background, floor, label)
PAIRS = [
    ("ink",      "surface",        10.0, "primary text on page - reads at 3.5 m"),
    ("ink",      "surface-raised", 7.0,  "primary text on panel"),
    ("ink-dim",  "surface",        7.0,  "secondary text on page"),
    ("ink-dim",  "surface-raised", 7.0,  "secondary text on panel"),
    ("accent",   "surface",        10.0, "accent on page - reads at 3.5 m"),
    ("accent",   "surface-raised", 7.0,  "accent on panel"),
    # The hero. Sits on the recessed flap tile and must read at 3.5 m, so it
    # carries the strictest floor in the project.
    ("time",     "surface-sunken", 10.0, "clock digits on flap tile - THE hero"),
    ("time",     "surface",        10.0, "clock digits on page ground"),
    ("ink-dim",  "surface-sunken", 7.0,  "board row on tile"),
]

# Not text. Checked only to confirm it stays LOW contrast -- a bright hairline is the
# worst burn-in shape there is (§7), so this one must fail a text floor on purpose.
NON_TEXT = [
    ("line",      "surface", 4.5, "divider - must stay BELOW this, see §7"),
    ("tile-edge", "surface", 4.5, "flap tile edge - static geometry, same rule"),
]

TEXT_TOKENS = ("ink", "ink-dim", "accent", "time")

# Below this max-minus-min channel spread a colour counts as a grey for the §4 band rule.
GREY_CHROMA = 40


def srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour):
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return (0.2126 * srgb_to_linear(r)
            + 0.7152 * srgb_to_linear(g)
            + 0.0722 * srgb_to_linear(b))


def chroma(hex_colour):
    """Crude max-minus-min channel spread. Enough to separate greys from real hues."""
    h = hex_colour.lstrip("#")
    ch = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return max(ch) - min(ch)


def ratio(fg, bg):
    a, b = luminance(fg), luminance(bg)
    lo, hi = min(a, b), max(a, b)
    return (hi + 0.05) / (lo + 0.05)


def check_theme(name, tokens):
    print("\n" + name.upper())
    print("-" * 68)
    failures = []

    for fg, bg, floor, note in PAIRS:
        r = ratio(tokens[fg], tokens[bg])
        ok = r >= floor
        print("  %-26s %6.2f:1  need %4.1f  %s   %s"
              % (fg + " on " + bg, r, floor, "PASS" if ok else "FAIL", note))
        if not ok:
            failures.append("%s: %s on %s is %.2f:1, needs %.1f:1"
                            % (name, fg, bg, r, floor))

    for fg, bg, ceiling, note in NON_TEXT:
        r = ratio(tokens[fg], tokens[bg])
        ok = r < ceiling
        print("  %-26s %6.2f:1  max  %4.1f  %s   %s"
              % (fg + " on " + bg, r, ceiling, "PASS" if ok else "FAIL", note))
        if not ok:
            failures.append("%s: %s is %.2f:1 against surface - too bright for a static "
                            "hairline (§7)" % (name, fg, r))

    print()
    for tok in TEXT_TOKENS:
        lum = luminance(tokens[tok]) * 100
        grey = chroma(tokens[tok]) < GREY_CHROMA
        in_band = grey and 40.0 <= lum <= 60.0
        if not grey:
            note = "saturated (chroma %d) - grey band rule does not apply" % chroma(tokens[tok])
        elif in_band:
            note = "grey in the forbidden 40-60% band"
        else:
            note = "grey, outside the weak band"
        print("  %-26s L=%5.1f%%              %s   %s"
              % (tok + " luminance", lum, "FAIL" if in_band else "PASS", note))
        if in_band:
            failures.append("%s: %s at L=%.1f%% is a grey inside the 40-60%% band §4 "
                            "forbids for text" % (name, tok, lum))

    return failures


# ---------------------------------------------------------------------------
# Count's palette (§13). It does not use the wall tokens at all -- Kinetic has
# its own ground, and the two themes do not share one, because the dead zone
# (§4) means a legal light ground has to be pale rather than mid. So light is
# not an inversion of dark: dark is bright shapes on near-black, light is dark
# shapes on chalk with a sky panel.
#
# Type gets the 10:1 glance floor. A hand or a block is a shape, not type, so it
# gets 3:1 -- the same distinction the palette card draws.
KIN_DARK = {
    "k-ground": "#120B2A",
    "k-panel":  "#B8E020",
    "k-type":   "#141018",
    "k-marks":  "#F6EEDD",
    "k-hour":   "#FFB000",
    "k-min":    "#F6EEDD",
    "k-sec":    "#FF5C93",
    "k-b1":     "#FF5C93",
    "k-b2":     "#6FD6FF",
    "k-b3":     "#FFB000",
}

KIN_LIGHT = {
    "k-ground": "#EDE6D8",
    "k-panel":  "#6FD6FF",
    "k-type":   "#141018",
    "k-marks":  "#141018",
    "k-hour":   "#120B2A",
    "k-min":    "#141018",
    "k-sec":    "#8C1D45",
    "k-b1":     "#1E0710",
    "k-b2":     "#120B2A",
    "k-b3":     "#8C1D45",
}

# (foreground, background, floor, label)
KIN_PAIRS = [
    ("k-type",  "k-panel",  10.0, "the hour, set INTO the panel - THE hero"),
    ("k-marks", "k-ground", 10.0, "dial marks"),
    ("k-hour",  "k-ground",  3.0, "hour hand - a shape, not type"),
    ("k-min",   "k-ground",  3.0, "minute hand"),
    ("k-sec",   "k-ground",  3.0, "second hand"),
    ("k-b1",    "k-ground",  3.0, "block 1"),
    ("k-b2",    "k-ground",  3.0, "block 2"),
    ("k-b3",    "k-ground",  3.0, "block 3"),
]


def check_kinetic(name, tokens):
    print("\n" + name.upper())
    print("-" * 68)
    failures = []
    for fg, bg, floor, note in KIN_PAIRS:
        r = ratio(tokens[fg], tokens[bg])
        ok = r >= floor
        print("  %-26s %6.2f:1  need %4.1f  %s   %s"
              % (fg + " on " + bg, r, floor, "PASS" if ok else "FAIL", note))
        if not ok:
            failures.append("%s: %s on %s is %.2f:1, needs %.1f:1"
                            % (name, fg, bg, r, floor))

    # The hands have to be told apart from each other, not just from the ground.
    for a, b in (("k-hour", "k-min"), ("k-min", "k-sec"), ("k-hour", "k-sec")):
        if tokens[a] == tokens[b]:
            failures.append("%s: %s and %s are the same colour - the hands would "
                            "be distinguishable by width alone" % (name, a, b))
    return failures


def main():
    print("doorframe colour tokens - contrast verification")
    print("floors: 7:1 text, 10:1 glance-critical (DESIGN-GUIDELINES.md §4)")
    failures = check_theme("dark theme (default)", DARK)
    failures += check_theme("light theme", LIGHT)
    failures += check_kinetic("count face - dark", KIN_DARK)
    failures += check_kinetic("count face - light", KIN_LIGHT)

    print("\n" + "=" * 68)
    if failures:
        print("%d FAILURE(S):\n" % len(failures))
        for f in failures:
            print("  - " + f)
        return 1
    print("All pairs pass. Tokens are safe to use.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
