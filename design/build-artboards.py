#!/usr/bin/env python3
"""Generate the analog clock-face artboards.

Every artboard is exactly 960x540 -- the measured CSS viewport (§11), k = 1.000.
Colour is existing tokens only; no new hex. Stroke widths are all >= the measured
2 CSS px floor, and mostly far above it, because two resampling stages sit between
the browser and the panel and thin features smear (§11).
"""
import math, json, pathlib

import re as _re

def _archivo():
    """The inlined Archivo subset, lifted straight out of the shipped page so the
    artboards can never drift from the font the wall actually renders."""
    src = (pathlib.Path(__file__).resolve().parent.parent / 'public' / 'index.html').read_text()
    return _re.search(r'url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)', src).group(1)


B64 = _archivo()
OUT = pathlib.Path(__file__).resolve().parent

FONT = ('@font-face{font-family:"Archivo";font-weight:800;font-style:normal;'
        'font-display:swap;src:url(data:font/woff2;base64,' + B64 + ') format("woff2");}')

TOKENS = """
.wall{
  --surface:#0D0B09; --surface-raised:#1A1714; --surface-sunken:#070605;
  --tile-edge:#3A342C; --ink:#ECE7E0; --ink-dim:#ABA49B;
  --accent:#FFB000; --line:#2C2823; --time:#FFB000;
}
.wall[data-theme="light"]{
  --surface:#DCD8D0; --surface-raised:#CBC6BC; --surface-sunken:#CFC9BF;
  --tile-edge:#ADA79C; --ink:#171512; --ink-dim:#332D26;
  --accent:#3B1C00; --line:#B4AFA4; --time:#171512;
}
"""

BASE = """
*,*::before,*::after{box-sizing:border-box;}
body{margin:0;background:#0D0B09;}
a{color:#FFB000;} a:hover{color:#ECE7E0;}
.wall{
  position:relative; width:960px; height:540px; overflow:hidden;
  background:var(--surface); color:var(--ink);
  font-family:"Archivo",Roboto,"Helvetica Neue",Arial,sans-serif;
  -webkit-font-smoothing:antialiased;
}
.safe{position:relative; width:100%; height:100%; padding:8px 14px;}
.row{
  display:flex; align-items:baseline; font-size:44px; font-weight:600;
  line-height:1.2; letter-spacing:0.34em; margin-right:-0.34em;
  text-transform:uppercase; color:var(--ink-dim); white-space:nowrap;
}
/* The second hand sweeps in 60 discrete steps rather than gliding. Cheaper --
   one composite a second instead of continuous animation on a box that
   throttles freely -- and mechanical, which is the point of the object.
   CSS-driven, so it costs no JS tick, exactly like the old separator. */
@keyframes df-sweep{ from{transform:rotate(0deg);} to{transform:rotate(360deg);} }
.sweep{ transform-origin:250px 250px; animation:df-sweep 60s steps(60) infinite; }
"""

HEAD = """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
  <style>
%(css)s
  </style>
</helmet>
%(body)s
</x-dc>
<script data-dc-script data-props='%(props)s'>
class Component extends DCLogic {
  renderVals() { return { theme: this.props.theme ?? 'dark' }; }
}
</script>
</body>
</html>
"""

PROPS = ('{"theme":{"editor":"enum","options":["dark","light"],"default":"dark",'
         '"section":"Wall"},"$preview":{"width":960,"height":540}}')


def write(name, css, body):
    (OUT / name).write_text(HEAD % {'css': FONT + TOKENS + BASE + css,
                                    'body': body, 'props': PROPS})
    print('wrote', name)


# ---------------------------------------------------------------------------
# Dial construction. Authored in a 500x500 viewBox, centre 250,250, so every
# artboard shares one coordinate system and the numbers below mean the same
# thing everywhere. The SVG is scaled by width/height on the <svg> element.
#
# 18:40:32 throughout -- the same instant the word-clock artboards used, and
# a configuration where no two hands overlap. NOT 10:10: the showroom pose
# hides exactly the collisions a real dial has to survive.
# ---------------------------------------------------------------------------
H, M, S = 18, 40, 32
A_HOUR = ((H % 12) + M / 60.0) / 12.0 * 360.0     # 200.0 deg
A_MIN  = M / 60.0 * 360.0                          # 240.0 deg
A_SEC  = S / 60.0 * 360.0                          # 192.0 deg


def hand(length, width, colour, angle, tail=0, rounded=False):
    """A hand pointing up from the centre, rotated clockwise. SVG rotate() is
    clockwise and 0deg is 12 o'clock, so the angle needs no conversion."""
    return ('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" fill="var(%s)"%s '
            'transform="rotate(%.2f 250 250)"/>'
            % (250 - width / 2.0, 250 - length, width, length + tail, colour,
               ' rx="%d"' % (width // 2) if rounded else '', angle))


def batons(w=12, ln=36, inset=18, colour='--ink-dim'):
    out = []
    for i in range(12):
        out.append('<rect x="%.1f" y="%d" width="%d" height="%d" fill="var(%s)" '
                   'transform="rotate(%d 250 250)"/>'
                   % (250 - w / 2.0, inset, w, ln, colour, i * 30))
    return ''.join(out)


def minute_ticks(w=4, ln=14, inset=18, colour='--ink-dim'):
    out = []
    for i in range(60):
        if i % 5 == 0:
            continue                      # the hour baton already owns this spoke
        out.append('<rect x="%.1f" y="%d" width="%d" height="%d" fill="var(%s)" '
                   'transform="rotate(%.1f 250 250)"/>'
                   % (250 - w / 2.0, inset, w, ln, colour, i * 6))
    return ''.join(out)


ROMAN = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']


def roman_numerals(radius=196, size=46):
    """I, V and X are all in the 39-glyph subset, so the numerals ship for free.

    Set UPRIGHT, not radially. A Roman dial traditionally faces its numerals outward,
    which leaves VI through VIII inverted at the bottom -- correct for a tower clock and
    a defect to a modern eye at a glance, which is what this display is read with.

    Upright caps the size instead: adjacent numerals are 100px apart along the arc at
    this radius, and VIII and VII are both wide, so 46px is the collision limit. That is
    cap 15mm, 15' at 3.5 m -- under the 20' floor, so the numerals are character and
    close-range detail, not what the time is read from. On a dial it never is: the hand
    angle carries it.

    IIII rather than IV at four: the clockmaker's convention, and it balances the VIII
    opposite it."""
    out = []
    for i, n in enumerate(ROMAN):
        a = math.radians(i * 30)
        x, y = 250 + radius * math.sin(a), 250 - radius * math.cos(a)
        out.append('<text x="%.1f" y="%.1f" fill="var(--ink-dim)" font-size="%d" '
                   'font-family="Archivo, Roboto, sans-serif" font-weight="800" '
                   'text-anchor="middle" dominant-baseline="central">%s</text>'
                   % (x, y, size, n))
    return ''.join(out)


def svg(inner, size=500, extra=''):
    return ('<svg width="%d" height="%d" viewBox="0 0 500 500" %s'
            'xmlns="http://www.w3.org/2000/svg">%s</svg>' % (size, size, extra, inner))


# The pivot is punched through the hands in the ground colour rather than drawn
# on top of them -- the same move as the old fold, and for the same reason: a
# bright dot at the busiest point on the dial is the worst burn-in shape there is.
PIVOT = '<circle cx="250" cy="250" r="12" fill="var(--surface)"/>'

# animation-delay is negative by the elapsed seconds, which starts the sweep already in
# phase. That is not a mockup trick -- it is how the shipped page would sync it, with one
# line of JS at mount and no per-second tick thereafter.
SECOND = ('<g class="sweep" style="animation-delay:-%ds"><rect x="247" y="34" '
          'width="6" height="230" fill="var(--ink-dim)"/></g>' % S)

DATE_STACK = ('<div class="meta"><span class="row">FRI</span>'
              '<span class="row">21 AUG</span></div>')


# ---------------------------------------------------------------------------
# 1. Main -- "Station". The full vocabulary: ring, twelve batons, sixty minute
#    ticks, baton hands. The most clock-like of the set and the most static ink
#    on the panel of any of them, at 3.3%.
#
#    Worth knowing before choosing it: at 3.5 m a 4px minute tick subtends 2.2',
#    barely above the ~1' acuity limit that makes the panel's dead red column
#    invisible. The ticks are texture at the far end of the room and detail only
#    at 1.5 m. They are not what you read the time from.
# ---------------------------------------------------------------------------
write('Main.dc.html', """
.station{display:flex; align-items:center; justify-content:flex-start; gap:56px;
         width:100%; height:100%; padding-left:10px;}
.station .meta{display:flex; flex-direction:column; gap:18px;}
""", """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="station">
      %s
      %s
    </div>
  </div>
</div>
""" % (svg('<circle cx="250" cy="250" r="244" fill="none" stroke="var(--ink-dim)" stroke-width="6"/>'
           + minute_ticks() + batons()
           + hand(150, 22, '--time', A_HOUR)
           + hand(212, 14, '--time', A_MIN)
           + SECOND + PIVOT, size=500), DATE_STACK))


# ---------------------------------------------------------------------------
# 2. Bare. No dial at all -- two hands and the punched pivot. 0.12% static ink,
#    the lowest of anything ever drawn for this display, and the only face here
#    with effectively nothing to burn in.
#
#    The trade is that reading it needs the eye to supply the twelve positions
#    itself, which is fine at a glance for "about twenty to seven" and useless
#    for anything finer. That is the same trade the word clock already makes.
# ---------------------------------------------------------------------------
def quarters(w=16, ln=48, inset=14, colour='--ink-dim'):
    """Twelve, three, six and nine only. Everything the eye needs to place a hand, and
    nothing it does not -- 0.33% static ink, against 1.0% for twelve batons."""
    return ''.join(
        '<rect x="%.1f" y="%d" width="%d" height="%d" fill="var(%s)" '
        'transform="rotate(%d 250 250)"/>' % (250 - w / 2.0, inset, w, ln, colour, i * 90)
        for i in range(4))


write('Quarters.dc.html', """
.quarters{display:flex; flex-direction:column; align-items:center; justify-content:center;
          width:100%; height:100%; gap:14px;}
.quarters .row{font-size:32px;}
""", """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="quarters">
      %s
      <div class="row"><span>FRI&nbsp; 21 AUG</span></div>
    </div>
  </div>
</div>
""" % svg(quarters()
          + hand(132, 26, '--time', A_HOUR)
          + hand(188, 17, '--time', A_MIN)
          + PIVOT, size=440))


# ---------------------------------------------------------------------------
# 3. Marks. Twelve batons, no ring and no minute ticks -- the circle is implied
#    by the batons rather than drawn. 1.0% static ink, and every mark left on
#    the dial is one you can actually resolve from the far end of the room.
#    This is what the panel's own limits argue for.
# ---------------------------------------------------------------------------
write('Marks.dc.html', """
.marks{display:flex; flex-direction:column; align-items:center; justify-content:center;
       width:100%; height:100%; gap:14px;}
.marks .row{font-size:32px;}
""", """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="marks">
      %s
      <div class="row"><span>FRI&nbsp; 21 AUG</span></div>
    </div>
  </div>
</div>
""" % svg(batons(w=14, ln=42, inset=16)
          + hand(128, 24, '--time', A_HOUR)
          + hand(180, 16, '--time', A_MIN)
          + PIVOT, size=430))


# ---------------------------------------------------------------------------
# 4. Sector. The minutes past the hour drawn as a filled wedge rather than
#    pointed at with a hand. It reads as a quantity instead of an angle, which
#    is a genuinely different way to tell the time and the most graphic option
#    here.
#
#    The wedge is NOT static ink -- it redraws every minute and sweeps the whole
#    dial every hour, so it costs nothing in burn-in despite its size. The hour
#    hand rides over it, punched out in the ground colour so it reads against
#    the amber, which is the fold trick from the very first face.
# ---------------------------------------------------------------------------
def arc(deg, r_out=232, r_in=192):
    """Minutes past the hour as a ring segment from 12, clockwise."""
    a = math.radians(deg)
    so, si = math.sin(a), math.cos(a)
    xo, yo = 250 + r_out * so, 250 - r_out * si
    xi, yi = 250 + r_in * so, 250 - r_in * si
    big = 1 if deg > 180 else 0
    return ('<path d="M 250 %d A %d %d 0 %d 1 %.1f %.1f L %.1f %.1f '
            'A %d %d 0 %d 0 250 %d Z" fill="var(--time)"/>'
            % (250 - r_out, r_out, r_out, big, xo, yo, xi, yi,
               r_in, r_in, big, 250 - r_in))


write('Sector.dc.html', """
.sector{display:flex; align-items:center; justify-content:flex-end; gap:60px;
        width:100%; height:100%; padding-right:6px;}
.sector .meta{display:flex; flex-direction:column; gap:18px; margin-right:auto; padding-left:10px;}
""", """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="sector">
      %s
      %s
    </div>
  </div>
</div>
""" % (DATE_STACK,
       svg(arc(A_MIN) + batons(w=10, ln=26, inset=64)
           + hand(140, 26, '--time', A_HOUR)
           + PIVOT, size=500)))


# ---------------------------------------------------------------------------
# 5. Roman. I, V and X are already in the 39-glyph subset, so numerals cost
#    nothing to ship -- the character comes from type the page already carries.
#    IIII at four rather than IV: the clockmaker's convention, and it balances
#    the VIII opposite. No ring, so the numerals are the dial.
# ---------------------------------------------------------------------------
write('Roman.dc.html', """
.roman{display:flex; flex-direction:column; align-items:center; justify-content:center;
       width:100%; height:100%; gap:12px;}
.roman .row{font-size:32px;}
""", """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="roman">
      %s
      <div class="row"><span>FRI&nbsp; 21 AUG</span></div>
    </div>
  </div>
</div>
""" % svg(roman_numerals()
          + hand(112, 22, '--time', A_HOUR)
          + hand(156, 15, '--time', A_MIN)
          + PIVOT, size=460))


# ---------------------------------------------------------------------------
# 6. Duet. The dial beside the phrase that is on the wall now, rather than
#    instead of it. The analog carries character and the words carry precision,
#    and neither has to win -- which is the honest answer to "an analog clock
#    says the same thing the word clock already says".
# ---------------------------------------------------------------------------
write('Duet.dc.html', """
.duet{display:flex; align-items:center; gap:52px; width:100%; height:100%; padding-left:8px;}
.duet .words{display:flex; flex-direction:column;}
.duet .lead{font-size:58px; font-weight:800; line-height:1.0; letter-spacing:0.04em;
            text-transform:uppercase; color:var(--ink-dim);}
.duet .hour{font-size:104px; font-weight:800; line-height:1.0; letter-spacing:0.02em;
            text-transform:uppercase; color:var(--time); margin-top:4px;}
.duet .row{font-size:32px; margin-top:24px;}
""", """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="duet">
      %s
      <div class="words">
        <div class="lead">TWENTY</div>
        <div class="lead">TO</div>
        <div class="hour">SEVEN</div>
        <div class="row"><span>FRI&nbsp; 21 AUG</span></div>
      </div>
    </div>
  </div>
</div>
""" % svg(batons(w=12, ln=34, inset=14)
          + hand(120, 20, '--time', A_HOUR)
          + hand(168, 14, '--time', A_MIN)
          + PIVOT, size=404))


# ---------------------------------------------------------------------------
# 7. The constraint card, specific to analog. The dial raises exactly one new
#    engineering question the digit and word faces never did -- static ink --
#    so the card answers it with numbers rather than leaving it to the wall.
# ---------------------------------------------------------------------------
MM = 0.5535
def arcmin(mm, m=3.5): return math.atan(mm / 1000 / m) * 180 / math.pi * 60

STROKES = [('HOUR HAND', 22), ('MINUTE HAND', 14), ('SECOND HAND', 6),
           ('HOUR BATON', 12), ('RING', 6), ('MINUTE TICK', 4)]
stroke_rows = '\n'.join(
    '          <div class="srow"><span class="sname">%s</span>'
    '<span class="sv">%dPX</span><span class="sv">%.1fMM</span>'
    '<span class="sv">%.1f&prime;</span><span class="sf">%s</span></div>'
    % (n, w, w * MM, arcmin(w * MM), 'x%d FLOOR' % (w // 2)) for n, w in STROKES)

SCREEN = 960 * 540
STATIC = [('STATION', 17071), ('ROMAN', 9600), ('STATION NO RING', 7872),
          ('MARKS', 5184), ('SECTOR', 3557), ('QUARTERS', 1728)]
static_rows = '\n'.join(
    '          <div class="brow"><span class="bname">%s</span>'
    '<span class="bar"><i style="width:%.1f%%"></i></span>'
    '<span class="bv">%.2f%%</span></div>'
    % (n, min(100.0, 100 * px / SCREEN * 25), 100 * px / SCREEN) for n, px in STATIC)

write('Dial.dc.html', """
.card{width:100%; height:100%; padding:2px 8px; display:flex; flex-direction:column; gap:12px;}
.card .title{font-size:26px; font-weight:800; letter-spacing:0.22em; color:var(--accent);
             text-transform:uppercase; margin-right:-0.22em;}
.card .colhead{font-family:"Roboto Mono",Menlo,Consolas,monospace; font-size:13px;
               font-weight:700; letter-spacing:0.14em; color:var(--ink-dim);
               text-transform:uppercase; padding-bottom:8px;
               border-bottom:2px solid var(--line); margin-bottom:10px;}
.card .cols{display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:34px;}
.card .srow,.card .brow{display:flex; align-items:center; gap:10px; height:30px;
  font-family:"Roboto Mono",Menlo,Consolas,monospace; font-size:13px; color:var(--ink);}
.card .sname,.card .bname{width:118px; color:var(--ink-dim); font-size:12px; letter-spacing:0.04em;}
.card .sv{width:52px;} .card .sf{font-size:11px; color:var(--accent);}
.card .bar{flex:1; height:14px; background:var(--surface-raised); display:block;}
.card .bar i{display:block; height:14px; background:var(--time);}
.card .bv{width:52px; text-align:right;}
.card .note{font-family:"Roboto Mono",Menlo,Consolas,monospace; font-size:13px;
            line-height:1.55; color:var(--ink); border-top:2px solid var(--line);
            padding-top:10px; margin-top:auto;}
.card .note b{color:var(--accent);}
""", """
<div class="wall" data-theme="dark">
  <div class="safe">
    <div class="card">
      <div class="title">DOORFRAME &middot; THE DIAL, IN NUMBERS</div>
      <div class="cols">
        <div>
          <div class="colhead">STROKE &nbsp; PX &nbsp; MM &nbsp; AT 3.5M</div>
%s
        </div>
        <div>
          <div class="colhead">STATIC INK &mdash; WHAT CAN BURN IN</div>
%s
        </div>
      </div>
      <div class="note">
        <b>Hands are not static ink.</b> They sweep the dial, so only the markers,
        ring and pivot count &mdash; and the 24-position drift cuts each mark's duty to
        roughly 60%%. For scale, the reverse-board direction was <b>31%%</b>.<br>
        <b>A 4px minute tick subtends 2.2&prime; at 3.5 m</b>, barely over the ~1&prime; acuity
        limit that makes the panel's dead red column invisible. Ticks are texture at the
        far end of the room, detail only at 1.5 m &mdash; never what you read the time from.<br>
        <b>Every static mark is --ink-dim, never --ink.</b> &sect;7 forbids a
        permanently-maximum-luminance element, and dial furniture never moves. At 7.97:1 it
        still clears the 7:1 text floor with room over. The hands keep the amber because
        hands sweep &mdash; they are not static ink.
      </div>
    </div>
  </div>
</div>
""" % (stroke_rows, static_rows))


# ---------------------------------------------------------------------------
# Canvas layout. The analog set gets its own page; the six faces from the
# earlier exploration keep theirs.
# ---------------------------------------------------------------------------
W, H_, COL, ROW = 960, 540, [0, 1060, 2120], [0, 840, 1680]

analog = [('Main.dc.html', COL[0], ROW[0], 'Station'),
          ('Marks.dc.html', COL[1], ROW[0], 'Marks'),
          ('Quarters.dc.html', COL[2], ROW[0], 'Quarters'),
          ('Sector.dc.html', COL[0], ROW[1], 'Sector'),
          ('Roman.dc.html', COL[1], ROW[1], 'Roman'),
          ('Duet.dc.html', COL[2], ROW[1], 'Duet'),
          ('Dial.dc.html', COL[1], ROW[2], 'The dial, in numbers')]

typo = [('Words.dc.html', COL[0], ROW[0], 'Words - on the wall now'),
        ('Platform.dc.html', COL[1], ROW[0], 'Platform - superseded'),
        ('Stacked.dc.html', COL[2], ROW[0], 'Stacked'),
        ('ReverseBoard.dc.html', COL[0], ROW[1], 'Reverse board'),
        ('Signal.dc.html', COL[1], ROW[1], 'Signal'),
        ('BoardSlots.dc.html', COL[2], ROW[1], 'Board with slots'),
        ('Tokens.dc.html', COL[1], ROW[2], 'Tokens and floors')]

NOTES = {
 'Main.dc.html': (
   "STATION — the full vocabulary.\n"
   "Ring, twelve batons, sixty minute ticks, baton hands. The most clock-like option and "
   "the most static ink of the set at 3.3% of the panel.\n"
   "Read the card before choosing it: at 3.5 m a 4px minute tick subtends 2.2′, barely "
   "over the acuity limit that makes the panel's dead red column invisible. The ticks are "
   "texture from across the room. You would be paying the most burn-in for the marks that "
   "carry the least."),
 'Marks.dc.html': (
   "MARKS — what the panel's own limits argue for.\n"
   "Twelve batons, no ring, no minute ticks; the circle is implied rather than drawn. 1.0% "
   "static ink, and every mark left is one you can actually resolve at 3.5 m.\n"
   "My pick of the six. It is the only one where the burn-in-safest choice and the "
   "legibility-best choice are the same choice."),
 'Quarters.dc.html': (
   "QUARTERS — twelve, three, six and nine, and nothing else.\n"
   "0.33% static ink: near enough to nothing that burn-in stops being a consideration at "
   "all.\n"
   "This started as BARE — two hands, no marks whatsoever — on the theory that your eye "
   "would supply the twelve positions. The render killed it: with no reference at all the "
   "hands read as a floating chevron, and at 18:40 both sit in one quadrant so there is "
   "not even an implied axis. Four marks cost almost nothing and give the frame back. "
   "Worth knowing that the purer idea was tried and does not work."),
 'Sector.dc.html': (
   "SECTOR — minutes as a quantity, not an angle.\n"
   "The most graphic option and a genuinely different way to read time — a quantity "
   "rather than an angle.\n"
   "Drawn as a rim arc, not a filled pie. The pie version reached 21% of the panel at :40 "
   "and 29% at :55 — not a burn-in problem, since it sweeps hourly, but the same "
   "night-glare objection that stood against the reverse board. The arc reads identically "
   "at 6.9%.\n"
   "It also fixed a real bug: over a filled pie the hour hand had to be punched out in the "
   "ground colour, which made it vanish the moment it fell outside the wedge. A dark centre "
   "lets it stay amber."),
 'Roman.dc.html': (
   "ROMAN — character from type the page already carries.\n"
   "I, V and X are all in the 39-glyph subset, so the numerals ship for free. IIII at four "
   "rather than IV: the clockmaker's convention, and it balances the VIII opposite it.\n"
   "1.9% static ink. Numerals at 44px read at 1.5 m but not at 3.5 m — like the ticks, "
   "they are for the approach, not the glance."),
 'Duet.dc.html': (
   "DUET — the dial beside the phrase, not instead of it.\n"
   "This is the honest answer to the objection that an analog clock says exactly what the "
   "word clock already says. It does — so let the dial carry character and the words carry "
   "precision, and neither has to win.\n"
   "Costs the most layout: both halves shrink, the phrase drops to 104px (cap 39mm, 38′ at "
   "3.5 m). Still well over the 20′ floor."),
 'Dial.dc.html': (
   "The one new engineering question a dial raises that digits and words never did — "
   "static ink — answered with numbers rather than left for the wall to reveal.\n"
   "Stroke widths are all multiples of the measured 2 CSS px floor."),
}

canvas = {
    'pages': [{'id': 'page-1', 'name': 'Analog'},
              {'id': 'page-2', 'name': 'Typographic'}],
    'artboards': (
        [{'file': f, 'x': x, 'y': y, 'w': W, 'h': H_, 'title': t,
          'print': 'fixed', 'page': 'page-1'} for f, x, y, t in analog] +
        [{'file': f, 'x': x, 'y': y, 'w': W, 'h': H_, 'title': t,
          'print': 'fixed', 'page': 'page-2'} for f, x, y, t in typo]),
    'annotations': [
        {'id': f.split('.')[0].lower(), 'x': x, 'y': y - 190, 'w': 520,
         'text': NOTES[f], 'page': 'page-1'} for f, x, y, _ in analog],
    'launch': {'view': 'canvas', 'page': 'page-1'},
}
(OUT / 'canvas.json').write_text(json.dumps(canvas, indent=2))
print('wrote canvas.json')
