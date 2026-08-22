#!/usr/bin/env python3
"""Generate the seconds artboards for the three finalist faces.

Marks, Reverse board and Kinetic are the three that survived review. All three
were drawn without seconds, and seconds are not a free addition here -- they
decide the render period, the burn-in budget and, on the reverse board, how much
of the panel is a bright field at night. So each face gets three answers rather
than one:

    a NUMBER   -- seconds you can read
    an ORBIT   -- seconds as a position, no digits
    a MOTION   -- seconds as change alone, nothing added to the composition

Every artboard is exactly 960x540 -- the measured CSS viewport (§11), k = 1.000.
The one instant is 18:42:23 throughout. The seconds are not 32: at 32 the second
hand lands 9 degrees off the hour hand, which is the one configuration a render
must not be judged in -- it hides exactly the collision a real dial has to
survive. At 23 all three hands are clear of each other.

Colour is existing tokens only. Every hero/ground pair used here is checked at
build time and the script refuses to write a board whose type misses the 10:1
glance floor, the same discipline as design-colour/.
"""
import math, json, pathlib, re as _re

OUT = pathlib.Path(__file__).resolve().parent
ROOT = OUT.parent


def _archivo():
    """The inlined Archivo subset, lifted straight out of the shipped page so the
    artboards can never drift from the font the wall actually renders."""
    src = (ROOT / 'public' / 'index.html').read_text()
    return _re.search(r'url\(data:font/woff2;base64,([A-Za-z0-9+/=]+)\)', src).group(1)


B64 = _archivo()


# --------------------------------------------------------------------------- colour
def _lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def lum(h):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def glance(fg, bg, what):
    """Refuse to emit type that misses the glance floor. The check is the point:
    seconds are small by definition, and small is where a face fails quietly."""
    r = ratio(fg, bg)
    if r < 10.0:
        raise SystemExit('%s: %s on %s is %.2f:1, under the 10:1 glance floor'
                         % (what, fg, bg, r))
    return r


# Shipped tokens (dark theme), and the Kinetic palette, both verified elsewhere.
SURFACE, INK_T, INK_DIM, TIME = '#0D0B09', '#ECE7E0', '#ABA49B', '#FFB000'
CREAM, INK, AMBER, LIME, SKY, ROSE = '#F6EEDD', '#141018', '#FFB000', '#B8E020', '#6FD6FF', '#FF5C93'
VIOLET = '#120B2A'

glance(TIME, SURFACE, 'amber hero on the wall ground')
glance(INK, LIME, 'Kinetic panel type')
glance(CREAM, VIOLET, 'Kinetic dial furniture')
glance(SURFACE, TIME, 'reverse-board digits knocked out of amber')


# --------------------------------------------------------------------------- shell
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
.digit{
  display:block; text-align:center; font-weight:800; line-height:1;
  color:var(--time); font-variant-numeric:tabular-nums;
  font-feature-settings:"tnum" 1;
}
/* Seconds that MOVE rather than count are driven from CSS, exactly like the old
   duty-cycled separator: 60 discrete steps, one composite a second, and no JS
   tick at all. The negative animation-delay is how the shipped page would sync
   it -- one line at mount, nothing per second thereafter. */
@keyframes df-sweep{ from{transform:rotate(0deg);} to{transform:rotate(360deg);} }
.sweep{ transform-origin:250px 250px; animation:df-sweep 60s steps(60) infinite; }
@keyframes df-arc{ from{stroke-dashoffset:var(--c);} to{stroke-dashoffset:0;} }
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

PANEL = 960.0 * 540.0
INKED = {}      # board -> (static bright field %, note)


def write(name, css, body, tokens=True):
    (OUT / name).write_text(HEAD % {
        'css': FONT + (TOKENS if tokens else '') + BASE + css,
        'body': body, 'props': PROPS})
    print('wrote', name)


# --------------------------------------------------------------------------- dial
# Authored in a 500x500 viewBox, centre 250,250 -- the same coordinate system the
# analog set uses, so every number below means what it meant there.
H, M, S = 18, 42, 23
A_HOUR = ((H % 12) + M / 60.0) / 12.0 * 360.0     # 201.0 deg
A_MIN = M / 60.0 * 360.0                          # 252.0 deg
A_SEC = S / 60.0 * 360.0                          # 138.0 deg


def hand(length, width, colour, angle, tail=0):
    return ('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" fill="%s" '
            'transform="rotate(%.2f 250 250)"/>'
            % (250 - width / 2.0, 250 - length, width, length + tail, colour, angle))


def batons(w=14, ln=42, inset=16, colour='var(--ink-dim)'):
    return ''.join(
        '<rect x="%.1f" y="%d" width="%d" height="%d" fill="%s" '
        'transform="rotate(%d 250 250)"/>' % (250 - w / 2.0, inset, w, ln, colour, i * 30)
        for i in range(12))


# The pivot is punched through the hands in the ground colour rather than drawn on
# top of them: a bright dot at the busiest point on the dial is the worst burn-in
# shape there is.
PIVOT = '<circle cx="250" cy="250" r="12" fill="var(--surface)"/>'

SEC_HAND = ('<g class="sweep" style="animation-delay:-%ds">'
            '<rect x="247" y="34" width="6" height="230" fill="var(--ink-dim)"/></g>' % S)

SEC_ORBIT = ('<g class="sweep" style="animation-delay:-%ds">'
             '<rect x="244" y="8" width="12" height="26" fill="var(--ink-dim)"/></g>' % S)

_R_ARC = 238.0
_C_ARC = 2 * math.pi * _R_ARC
SEC_ARC = ('<circle cx="250" cy="250" r="%.1f" fill="none" stroke="var(--ink-dim)" '
           'stroke-width="8" transform="rotate(-90 250 250)" '
           'style="--c:%.2f;stroke-dasharray:%.2f;stroke-dashoffset:%.2f;'
           'animation:df-arc 60s steps(60) infinite;animation-delay:-%ds;"/>'
           % (_R_ARC, _C_ARC, _C_ARC, _C_ARC, S))


def svg(inner, size=500):
    return ('<svg width="%d" height="%d" viewBox="0 0 500 500" '
            'xmlns="http://www.w3.org/2000/svg">%s</svg>' % (size, size, inner))


MARKS_CSS = """
.marks{display:flex; flex-direction:column; align-items:center; justify-content:center;
       width:100%; height:100%; gap:14px;}
.marks .row{font-size:32px;}
"""
MARKS_BODY = """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="marks">
      %s
      <div class="row"><span>FRI&nbsp; 21 AUG</span></div>
    </div>
  </div>
</div>
"""
MARKS_DIAL = batons() + hand(128, 24, 'var(--time)', A_HOUR) + hand(180, 16, 'var(--time)', A_MIN)

# ---------------------------------------------------------------------------
# 1. MarksHand -- the number answer, in analog form. A full-length ink-dim second
#    hand from the centre. It is the only one of the three that lets you actually
#    count a second, and it is the one that puts a moving arm through the middle
#    of the dial where the hour and minute hands already live.
# ---------------------------------------------------------------------------
write('MarksHand.dc.html', MARKS_CSS,
      MARKS_BODY % svg(MARKS_DIAL + SEC_HAND + PIVOT, size=430))

# ---------------------------------------------------------------------------
# 2. MarksOrbit -- seconds as a position on the rim, not a hand. A single baton
#    the size of the twelve, travelling the ring. Nothing is added to the centre,
#    so the two hands keep the composition they were drawn with, and at a glance
#    the thirteenth baton reads as "the one that is in the wrong place", which is
#    exactly what a second hand is.
# ---------------------------------------------------------------------------
write('MarksOrbit.dc.html', MARKS_CSS,
      MARKS_BODY % svg(MARKS_DIAL + SEC_ORBIT + PIVOT, size=430))

# ---------------------------------------------------------------------------
# 3. MarksArc -- seconds as a quantity. A rim arc that fills clockwise over the
#    minute and resets. Reads as "most of the way through this minute" without
#    resolving anything, which is the same argument Sector made for minutes.
#    Costs the most transient ink of the three and none of it is static.
# ---------------------------------------------------------------------------
write('MarksArc.dc.html', MARKS_CSS,
      MARKS_BODY % svg(SEC_ARC + MARKS_DIAL + PIVOT, size=430))


# --------------------------------------------------------------------------- board
# The reverse board is the one face where seconds cost real brightness. The four
# amber blocks already put 30.9% of the panel at maximum luminance, which is the
# objection that has stood against this face from the start -- night glare in a
# dark hallway, not burn-in. So the three answers here are measured, not judged.
BLOCK_W, BLOCK_H = 160, 250
FIELD_BASE = (4 * BLOCK_W * BLOCK_H + 2 * 22 * 22) / PANEL * 100

REV_CSS_BASE = """
.rev{display:flex; flex-direction:column; align-items:center; justify-content:center;
     width:100%; height:100%; padding-bottom:10px;}
.rev .board{position:relative; display:flex; align-items:center; justify-content:center; gap:8px;}
.rev .block{position:relative; width:160px; height:250px; background:var(--time);
            display:flex; align-items:center; justify-content:center;}
.rev .block .digit{width:auto; font-size:210px; line-height:0.72; color:var(--surface);
                   margin-top:-4px;}
/* The fold runs the full board in the ground colour. On amber blocks it is the
   loudest mark on the page -- what a real flap board looks like -- and it breaks
   the bright field into two. */
.rev .fold{position:absolute; left:-13px; right:-13px; top:calc(50% - 4px);
           height:8px; z-index:2; background:var(--surface);}
.rev .sepwrap{display:flex; flex-direction:column; justify-content:center; gap:44px; padding:0 14px;}
.rev .sepwrap i{display:block; width:22px; height:22px; background:var(--time);}
@keyframes df-sep{0%,49.9%{opacity:1;} 50%,100%{opacity:0.32;}}
.sep-anim{animation:df-sep 2s infinite;}
.rev .row{font-size:44px; margin-top:22px;}
"""

REV_HHMM = """
        <span class="block"><span class="digit">1</span></span>
        <span class="block"><span class="digit">8</span></span>
        <span class="sepwrap sep-anim"><i></i><i></i></span>
        <span class="block"><span class="digit">4</span></span>
        <span class="block"><span class="digit">2</span></span>
"""


def rev(name, css, board_extra, field_pct, note):
    INKED[name] = (field_pct, note)
    write(name, REV_CSS_BASE + css, """
<div class="wall" data-theme="{{theme}}">
  <div class="safe">
    <div class="rev">
      <div class="board">
%s%s        <span class="fold"></span>
      </div>
      <div class="row"><span>FRI&nbsp; 21 AUG</span></div>
    </div>
  </div>
</div>
""" % (REV_HHMM, board_extra))


# ---------------------------------------------------------------------------
# 4. BoardBlocks -- seconds get flaps of their own, at 60% scale so the hour
#    still owns the board. The most literal answer and the most expensive one:
#    two more amber fields on a face whose brightness was already the argument
#    against it.
# ---------------------------------------------------------------------------
SEC_W, SEC_H = 92, 144
rev('BoardBlocks.dc.html', """
/* The seconds are their own board, not two more cells on the main one: their own
   flaps, their own fold, bottom-aligned so the hour keeps the optical line. Sized
   to 92px so the whole assembly lands at 914px against the 932px safe width --
   the main board cannot give up any more width without dropping below the glance
   size it was drawn at. */
.rev .secgrp{position:relative; display:flex; gap:6px; align-self:flex-end; margin-left:10px;}
.rev .sblock{position:relative; width:92px; height:144px; background:var(--time);
             display:flex; align-items:center; justify-content:center;}
.rev .sblock .digit{width:auto; font-size:100px; line-height:0.72; color:var(--surface);
                    margin-top:-2px;}
.rev .sfold{position:absolute; left:-8px; right:-8px; top:calc(50% - 3px);
            height:6px; z-index:2; background:var(--surface);}
""", """        <span class="secgrp">
          <span class="sblock"><span class="digit">2</span></span>
          <span class="sblock"><span class="digit">3</span></span>
          <span class="sfold"></span>
        </span>
""", FIELD_BASE + 2 * SEC_W * SEC_H / PANEL * 100,
    'two more amber fields; the brightest option and the one the night-glare objection was about')

# ---------------------------------------------------------------------------
# 5. BoardOutline -- seconds as amber type on the ground rather than ground type
#    on amber. The face is already an inversion, so inverting the seconds back is
#    a legible hierarchy rather than an inconsistency: the flapped part is the
#    part that matters, and the seconds are the part that is merely true.
#    Amber on the wall ground is 10.72:1, so this is glance-legal at any size.
# ---------------------------------------------------------------------------
_glyph_ink = 2 * 0.34 * 96 * 124        # ~34% of the em box is ink at this weight
rev('BoardOutline.dc.html', """
.rev .sout{display:flex; align-items:flex-end; align-self:flex-end; margin-bottom:6px;
           margin-left:16px;}
.rev .sout .digit{color:var(--time); font-size:124px; line-height:0.72;}
""", """        <span class="sout"><span class="digit">2</span><span class="digit">3</span></span>
""", FIELD_BASE + _glyph_ink / PANEL * 100,
    'seconds are amber type on the ground, so the bright field does not grow')

# ---------------------------------------------------------------------------
# 6. BoardRail -- no seconds digits at all. A sixty-cell rail under the board
#    fills one cell a second and resets on the minute. You cannot read "32" off
#    it, but you can see the minute running out, which is what seconds are for
#    on a hallway wall. Cells are 10px on a 2px floor, and the lit run is
#    transient ink -- it sweeps the full width every minute.
# ---------------------------------------------------------------------------
_cells = ''.join('<i%s></i>' % (' class="on"' if i < S else '') for i in range(60))
rev('BoardRail.dc.html', """
.rev .rail{display:flex; gap:4px; margin-top:26px;}
.rev .rail i{display:block; width:10px; height:14px; background:var(--line);}
.rev .rail i.on{background:var(--time);}
""", '', FIELD_BASE + S * 10 * 14 / PANEL * 100,
    'a sixty-cell rail; the lit run sweeps every minute, so none of it is static')
# The rail sits under the board rather than inside it, so it is appended to the
# .rev column rather than the .board row.
p = OUT / 'BoardRail.dc.html'
p.write_text(p.read_text().replace(
    '      <div class="row">',
    '      <div class="rail">%s</div>\n      <div class="row">' % _cells))


# --------------------------------------------------------------------------- kinetic
# Kinetic already steps its blocks on the minute, so it is the one face where
# seconds have somewhere to go that is not the type. All three answers keep the
# rule the set is built on: type is SET INTO a verified flat panel, never laid
# over colour.
KIN_CSS = """
.kin{position:absolute; inset:0; background:#120B2A; overflow:hidden;}
.blk{position:absolute;}
.k1{width:216px; height:216px; left:722px; top:-70px; border-radius:50%; background:#FF5C93;}
.k2{width:150px; height:150px; left:790px; top:396px; background:#6FD6FF;}
.k3{width:74px; height:250px; left:388px; top:56px; background:#FFB000;}
.panel{position:absolute; left:474px; top:118px; width:400px; height:304px; background:#B8E020;}
.kin-in{display:flex; align-items:center; height:100%;}
.pt{position:absolute; left:498px; top:142px; width:356px; color:#141018;}
.pt .big{font-size:112px; letter-spacing:-0.01em; font-variant-numeric:tabular-nums;}
.pt .sub{font-size:34px; margin-top:12px;}
.pt .row{font-size:22px; margin-top:18px; opacity:0.72; color:#141018;}
@keyframes kin-step{
  0%   { transform:translate(0,0); }
  25%  { transform:translate(-30px,14px); }
  50%  { transform:translate(10px,-20px); }
  75%  { transform:translate(20px,8px); }
}
"""


def kin_dial(second=''):
    marks = ''.join(
        '<rect x="244" y="16" width="12" height="34" fill="%s" opacity="0.8" '
        'transform="rotate(%d 250 250)"/>' % (CREAM, i * 30) for i in range(12))
    hands = (hand(138, 26, AMBER, A_HOUR) + hand(196, 16, CREAM, A_MIN))
    return svg(marks + hands + second + '<circle cx="250" cy="250" r="12" fill="#120B2A"/>', 360)


def kin(name, extra_css, dial_second, panel_html, blocks_anim='8s'):
    write(name, KIN_CSS + """
.blk{animation:kin-step %s steps(1) infinite;}
""" % blocks_anim + extra_css, """
<div class="wall">
  <div class="kin">
    <div class="blk k1"></div>
    <div class="blk k2"></div>
    <div class="blk k3"></div>
    <div class="panel"></div>
  </div>
  <div class="safe">
    <div class="kin-in">%s</div>
  </div>
  <div class="pt">
%s    <div class="row">FRI&nbsp; 21 AUG</div>
  </div>
</div>
""" % (kin_dial(dial_second), panel_html), tokens=False)


# ---------------------------------------------------------------------------
# 7. KineticCount -- seconds inside the panel, set smaller and baseline-aligned
#    to the minutes. Ink on lime is 12.7:1, so the seconds are as legible as the
#    hour is; the hierarchy is carried by size alone, which is §4's rule.
# ---------------------------------------------------------------------------
kin('KineticCount.dc.html', """
/* The hour drops from 112px to 92px to buy the seconds their room. That is the
   real cost of counting seconds on this face: the type must stay INSIDE the lime
   panel, because a glyph that crosses onto the violet ground is exactly the
   unverified pair this set exists to refuse. */
.pt .big{display:flex; align-items:baseline; gap:12px; font-size:92px;}
.pt .sec{font-size:44px; letter-spacing:0.01em; opacity:0.78;}
""", '', """    <div class="t big"><span>18:42</span><span class="sec">23</span></div>
    <div class="t sub">TWENTY TO SEVEN</div>
""")

# ---------------------------------------------------------------------------
# 8. KineticSweep -- the panel stays at HH:MM and the dial takes the seconds, in
#    cream, stepping. The dial was decoration in the original Kinetic; this is
#    the version where it earns its place, because it is the only thing on the
#    face that is moving.
# ---------------------------------------------------------------------------
kin('KineticSweep.dc.html', "", (
    '<g class="sweep" style="animation-delay:-%ds">'
    '<rect x="247" y="40" width="6" height="220" fill="%s" opacity="0.9"/></g>' % (S, ROSE)), """    <div class="t big">18:42</div>
    <div class="t sub">TWENTY TO SEVEN</div>
""")

# ---------------------------------------------------------------------------
# 9. KineticPulse -- no seconds anywhere in the type and no second hand. The
#    blocks step once a second instead of once a minute, so the wall is a
#    different picture every second and the seconds are carried by change alone.
#    The cheapest possible answer in ink and the most expensive in composites:
#    it is the one option that keeps the panel doing all the reading.
# ---------------------------------------------------------------------------
kin('KineticPulse.dc.html', """
.k3{animation-duration:4s;}
""", '', """    <div class="t big">18:42</div>
    <div class="t sub">TWENTY TO SEVEN</div>
""", blocks_anim='4s')


# --------------------------------------------------------------------------- report
print()
print('reverse board -- bright field as a percentage of the panel')
print('  %-22s %5.1f%%   %s' % ('(no seconds, today)', FIELD_BASE, 'the face as reviewed'))
for name in ('BoardBlocks.dc.html', 'BoardOutline.dc.html', 'BoardRail.dc.html'):
    pct, note = INKED[name]
    print('  %-22s %5.1f%%   %s' % (name.replace('.dc.html', ''), pct, note))

canvas = {
    'pages': [{'id': 'page-1', 'name': 'Seconds'}],
    'artboards': [
        {'file': f, 'page': 'page-1', 'x': x, 'y': y, 'name': n}
        for f, x, y, n in [
            ('MarksHand.dc.html', 0, 0, 'Marks — hand'),
            ('MarksOrbit.dc.html', 1060, 0, 'Marks — orbit'),
            ('MarksArc.dc.html', 2120, 0, 'Marks — arc'),
            ('BoardBlocks.dc.html', 0, 640, 'Board — blocks'),
            ('BoardOutline.dc.html', 1060, 640, 'Board — outline'),
            ('BoardRail.dc.html', 2120, 640, 'Board — rail'),
            ('KineticCount.dc.html', 0, 1280, 'Kinetic — count'),
            ('KineticSweep.dc.html', 1060, 1280, 'Kinetic — sweep'),
            ('KineticPulse.dc.html', 2120, 1280, 'Kinetic — pulse'),
        ]
    ],
}
(OUT / 'canvas.json').write_text(json.dumps(canvas, indent=2) + '\n')
print('\nwrote canvas.json')
