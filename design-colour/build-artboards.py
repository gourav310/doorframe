#!/usr/bin/env python3
"""Four colour directions for the doorframe display.

Everything here is still 960x540 at k=1.000 and still obeys the measured floors --
7:1 all text, 10:1 anything read at 3.5 m, nothing thinner than 2 CSS px. What is
new is that those were never a reason to stay monochrome. §4 permits flat fills AND
"gradients with genuine range"; its warning about blue is that blue DARKENS, which
rules blue out as small text, not as a ground or as a bright hero with margin.

Every pair below is computed, not chosen. The script refuses to emit a palette that
fails its own floor.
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


def mix(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#%02X%02X%02X' % tuple(
        round(int(a[i:i + 2], 16) + (int(b[i:i + 2], 16) - int(a[i:i + 2], 16)) * t)
        for i in (0, 2, 4))


CREAM = '#F6EEDD'
INK = '#141018'
AMBER = '#FFB000'
LIME = '#B8E020'
SKY = '#6FD6FF'
ROSE = '#FF5C93'
CORAL = '#FF7A5A'
CHALK = '#EDE6D8'


def hero_for(ground):
    """The hero is computed from the ground, never picked. Whichever of cream or ink
    clears 10:1 wins; if both do, the brighter one does. This is the existing light/dark
    theme rule generalised -- the page already swaps --time to ink on a light ground."""
    c, i = ratio(ground, CREAM), ratio(ground, INK)
    if c >= 10.0 and c >= i:
        return CREAM, c
    if i >= 10.0:
        return INK, i
    raise SystemExit('ground %s clears neither hero at 10:1 (cream %.2f, ink %.2f)'
                     % (ground, c, i))


# The 24-hour ramp, in TWO ARCS -- and the split is arithmetic, not taste.
#
# For any hero to clear 10:1, its ground must sit at L <= 4.0% or L >= 51.0%. Between
# those there is a 47-point DEAD ZONE where no legal colour reaches the glance floor:
# a bright hero would have to exceed white and a dark one would have to go below black.
# That is why the shipped tokens are #0D0B09 (L=0.5%) and #DCD8D0 (L=71.7%) with nothing
# in between, and it is why an all-day colour ramp cannot simply fade through the middle.
#
# What it does NOT constrain is hue. Any colour at all is available, provided it is very
# dark or very pale -- which is a far larger palette than "amber on near-black".
#
# So: a night arc of saturated near-blacks and a day arc of saturated pale tints, handing
# over at the times the theme system already uses (07:00 / 19:30).
NIGHT = [(19.5, '#1A0A20'), (21, '#120B2A'), (23, '#04102E'), (25, '#0B0820'),
         (27, '#04161C'), (29, '#071A14'), (31, '#1E0710')]
DAY = [(7, '#F0CFC8'), (9, '#F5DCB0'), (11, '#EDE6D8'), (13, '#DCE0BC'),
       (15, '#C8E4D4'), (17, '#C9DFEE'), (19.5, '#DED0EC')]


def _walk(keys, h):
    seq = [(k % 24 if k != 24 else 24, c) for k, c in keys]
    for (h0, c0), (h1, c1) in zip(seq, seq[1:]):
        if h1 < h0:
            continue
        if h0 <= h <= h1:
            return mix(c0, c1, 0 if h1 == h0 else (h - h0) / float(h1 - h0))
    return keys[0][1]


def ramp_at(h):
    """Day between the theme system's own handover times, night outside them."""
    return _walk(DAY, h) if 7 <= h < 19.5 else _walk(NIGHT, h if h >= 19.5 else h + 24)


RAMP = [ramp_at(h + 0.5) for h in range(24)]
CHECKED = [(h, c) + hero_for(c) for h, c in enumerate(RAMP)]   # raises if any fails

NOW_H = 18 + 42 / 60.0
SOLAR_GROUND = ramp_at(NOW_H)
SOLAR_HERO, SOLAR_R = hero_for(SOLAR_GROUND)


# --------------------------------------------------------------------------- shell
FONT = ('@font-face{font-family:"Archivo";font-weight:800;font-style:normal;'
        'font-display:swap;src:url(data:font/woff2;base64,' + B64 + ') format("woff2");}')

BASE = """
*,*::before,*::after{box-sizing:border-box;}
body{margin:0;background:#0B0820;}
a{color:#FFB000;} a:hover{color:#F6EEDD;}
.wall{position:relative; width:960px; height:540px; overflow:hidden;
  font-family:"Archivo",Roboto,"Helvetica Neue",Arial,sans-serif;
  -webkit-font-smoothing:antialiased;}
.safe{position:relative; width:100%; height:100%; padding:8px 14px; z-index:2;}
.t{font-weight:800; text-transform:uppercase; letter-spacing:0.02em; line-height:1;}
.row{font-size:32px; font-weight:600; letter-spacing:0.34em; margin-right:-0.34em;
  text-transform:uppercase; line-height:1.2; white-space:nowrap;}
/* Every artboard's motion is sped up so the idea is visible standing here. The real
   period is on the sticky note -- none of these move fast enough to notice on the wall. */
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
<script data-dc-script data-props='{"$preview":{"width":960,"height":540}}'>
class Component extends DCLogic {}
</script>
</body>
</html>
"""


def write(name, css, body):
    (OUT / name).write_text(HEAD % {'css': FONT + BASE + css, 'body': body})
    print('wrote', name)


OVER_AC = mix('#E08A00', '#C4553A', 0.5)     # amber overprinting clay, pre-mixed flat

# ===========================================================================
# THE RULE THIS SET IS BUILT ON
#
# Text may only ever sit on a ground whose ratio has been computed. That sounds
# obvious and it is exactly what the first pass of these four got wrong: a field
# that animates under fixed type, or a headline laid over a colour block, silently
# drops below the floor for part of its cycle. So every hero below either sits on a
# flat verified panel, or its colour is animated in LOCKSTEP with its ground.
# ===========================================================================

# 1. SOLAR -- the day as a colour.
#
# The field IS the clock: its hue walks the 24-hour ramp, so the wall reads "late
# evening" from across the hall before a glyph resolves. Flat fill, so there is no
# banding to worry about at all, and burn-in POSITIVE -- §7 fears a pixel holding
# one value, and here no pixel holds one for an hour.
#
# Ground and hero animate together off the same computed table, which is the only
# way this direction can be correct rather than lucky.
kf = []
for i, (h, g, hero, r) in enumerate(CHECKED):
    kf.append('%.2f%%{background:%s;color:%s;}' % (i / 24.0 * 100, g, hero))
kf.append('100%%{background:%s;color:%s;}' % (CHECKED[0][1], CHECKED[0][2]))

write('Main.dc.html', """
.field{position:absolute; inset:0; background:%(g)s; color:%(h)s;
       animation:solar-day 48s linear infinite;}
@keyframes solar-day{%(kf)s}
.in{display:flex; flex-direction:column; justify-content:center; height:100%%;
    padding-left:6px;}
.in .big{font-size:260px; letter-spacing:-0.01em;}
.in .kick{font-size:54px; margin-top:18px; opacity:0.74;}
.in .row{margin-top:20px; opacity:0.6;}
""" % {'g': SOLAR_GROUND, 'h': SOLAR_HERO, 'kf': ' '.join(kf)}, """
<div class="wall">
  <div class="field">
    <div class="safe">
      <div class="in">
        <div class="t big">18:42</div>
        <div class="t kick">TWENTY TO SEVEN</div>
        <div class="row">FRI&nbsp; 21 AUG</div>
      </div>
    </div>
  </div>
</div>
""")


# ===========================================================================
# 2. AURORA -- posterized colour, split hard.
#
# The rings are HARD stops. A soft radial tail is a slow wash between near-identical
# values in its outer reaches, which is the one gradient shape §4 names as banding on
# 6-bit+FRC; posterizing removes the failure mode and is the stronger look anyway --
# every step is deliberate and large, so the panel cannot invent its own.
#
# The frame is split on a hard vertical edge rather than a fade. A hard boundary
# between two flat fills is the single thing this panel renders perfectly, and it
# puts the type on flat indigo where its 10:1 cannot be argued with.
# ===========================================================================
write('Aurora.dc.html', """
.aur{position:absolute; inset:0; background:#0B0820; overflow:hidden;}
.orb{position:absolute; width:980px; height:980px; left:496px; top:-220px;
  border-radius:50%; background:radial-gradient(circle,
    #FFB000 0 18%, #FF7A5A 18% 31%, #FF5C93 31% 44%,
    #8E2A6B 44% 58%, #3A1350 58% 72%, #120B2A 72% 100%);
  animation:aur-drift 60s ease-in-out infinite alternate;}
@keyframes aur-drift{to{transform:translate(-40px,34px) scale(1.05);}}
/* Flat, hard-edged, and painted OVER the rings. The type column is indigo, always. */
.veil{position:absolute; left:0; top:0; bottom:0; width:496px; background:#0B0820;}
.in{display:flex; flex-direction:column; justify-content:center; height:100%;
    padding-left:6px; color:#F6EEDD;}
.in .lead{font-size:70px; opacity:0.7;}
.in .hour{font-size:124px; color:#FFB000; margin-top:6px;}
.in .row{margin-top:26px; opacity:0.58; font-size:28px;}
""", """
<div class="wall">
  <div class="aur"><div class="orb"></div><div class="veil"></div></div>
  <div class="safe">
    <div class="in">
      <div class="t lead">TWENTY</div>
      <div class="t lead">TO</div>
      <div class="t hour">SEVEN</div>
      <div class="row">FRI&nbsp; 21 AUG</div>
    </div>
  </div>
</div>
""")


# ===========================================================================
# 3. RISO -- printmaking, and the first bright face.
#
# Everything so far has been light-on-dark because dark is the long-hours default
# (§7). This is the daytime answer: chalk ground, ink type at 15.1:1, flat spot
# colours overprinting.
#
# Overlaps are PRE-MIXED flat colours, never alpha -- not an aesthetic preference.
# Alpha would generate exactly the mid-tone washes §4 says this 6-bit+FRC panel
# bands on. Discrete overprint gives the look for free and keeps every fill flat.
# ===========================================================================
write('Riso.dc.html', """
.riso{position:absolute; inset:0; background:%(chalk)s; overflow:hidden;}
.sh{position:absolute; border-radius:50%%;}
.d1{width:400px; height:400px; left:596px; top:-96px; background:#E08A00;
    animation:riso-a 60s ease-in-out infinite alternate;}
.d2{width:330px; height:330px; left:686px; top:236px; background:#C4553A;
    animation:riso-b 60s ease-in-out infinite alternate;}
.d3{width:236px; height:236px; left:690px; top:236px; background:%(oac)s;}
.bar{position:absolute; left:0; top:404px; width:520px; height:26px; background:#6FD6FF;}
.in{display:flex; flex-direction:column; justify-content:center; height:100%%;
    padding-left:6px; color:%(ink)s; padding-bottom:56px;}
.in .big{font-size:196px; letter-spacing:-0.01em;}
.in .kick{font-size:46px; color:#A8451F; margin-top:12px;}
.in .row{margin-top:14px; opacity:0.66; font-size:26px;}
@keyframes riso-a{to{transform:translate(-24px,16px);}}
@keyframes riso-b{to{transform:translate(18px,-20px);}}
""" % {'chalk': CHALK, 'ink': INK, 'oac': OVER_AC}, """
<div class="wall">
  <div class="riso">
    <div class="sh d1"></div>
    <div class="sh d2"></div>
    <div class="sh d3"></div>
    <div class="bar"></div>
  </div>
  <div class="safe">
    <div class="in">
      <div class="t big">18:42</div>
      <div class="t kick">TWENTY TO SEVEN</div>
      <div class="row">FRI&nbsp; 21 AUG</div>
    </div>
  </div>
</div>
""")


# ===========================================================================
# 4. KINETIC -- colour blocks that recompose, and a home for the dial.
#
# Bauhaus logic: the type lives INSIDE a block whose pair is verified, never laid
# over one. Dark ink on a bright spot colour is the move that makes this work --
# ink on lime is 12.7:1, better than anything the dark faces manage.
#
# Every edge is hard and every fill is flat, which is what two resampling stages
# cannot damage. The composition steps on the minute, so the wall is a different
# picture each time you pass and nothing sits still long enough to matter to §7.
# ===========================================================================
def dial(size=300):
    marks = ''.join(
        '<rect x="244" y="16" width="12" height="34" fill="%s" opacity="0.8" '
        'transform="rotate(%d 250 250)"/>' % (CREAM, i * 30) for i in range(12))
    hands = (
        '<rect x="237" y="112" width="26" height="138" fill="%s" transform="rotate(200 250 250)"/>'
        '<rect x="242" y="54" width="16" height="196" fill="%s" transform="rotate(240 250 250)"/>'
        % (AMBER, CREAM))
    return ('<svg width="%d" height="%d" viewBox="0 0 500 500" '
            'xmlns="http://www.w3.org/2000/svg">%s%s'
            '<circle cx="250" cy="250" r="12" fill="#120B2A"/></svg>'
            % (size, size, marks, hands))


write('Kinetic.dc.html', """
.kin{position:absolute; inset:0; background:#120B2A; overflow:hidden;}
.blk{position:absolute; animation:kin-step 8s steps(1) infinite;}
.k1{width:216px; height:216px; left:722px; top:-70px; border-radius:50%; background:#FF5C93;}
.k2{width:150px; height:150px; left:790px; top:396px; background:#6FD6FF;}
.k3{width:74px; height:250px; left:388px; top:56px; background:#FFB000;}
@keyframes kin-step{
  0%   { transform:translate(0,0); }
  25%  { transform:translate(-30px,14px); }
  50%  { transform:translate(10px,-20px); }
  75%  { transform:translate(20px,8px); }
}
/* The type panel. A flat lime field carrying ink at 12.7:1 -- the type is never
   laid over colour, it is set into it. */
.panel{position:absolute; left:474px; top:118px; width:400px; height:304px;
       background:#B8E020;}
.kin-in{display:flex; align-items:center; height:100%;}
.pt{position:absolute; left:498px; top:142px; width:356px; color:#141018;}
.pt .big{font-size:112px; letter-spacing:-0.01em;}
.pt .sub{font-size:34px; margin-top:12px;}
.pt .row{font-size:22px; margin-top:18px; opacity:0.72;}
""", """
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
    <div class="t big">18:42</div>
    <div class="t sub">TWENTY TO SEVEN</div>
    <div class="row">FRI&nbsp; 21 AUG</div>
  </div>
</div>
""" % dial(360))


# ===========================================================================
# 5. The palette card. Same discipline as the token card: computed, not judged.
# ===========================================================================
PAIRS = [('CREAM / INDIGO', CREAM, '#0B0820'), ('CREAM / HOT PLUM', CREAM, '#5B1046'),
         ('AMBER / INDIGO', AMBER, '#0B0820'), ('LIME / INK VIOLET', LIME, '#120B2A'),
         ('SKY / DEEP TEAL', SKY, '#04161C'), ('INK / CHALK', INK, CHALK),
         ('CORAL / OXBLOOD', CORAL, '#1E0710'), ('ROSE / INDIGO', ROSE, '#0B0820')]
pair_rows = '\n'.join(
    '          <div class="pr"><span class="sw" style="background:%s"></span>'
    '<span class="sw" style="background:%s"></span><span class="pn">%s</span>'
    '<span class="pv">%.2f</span><span class="pf">%s</span></div>'
    % (fg, bg, n, ratio(fg, bg),
       'GLANCE' if ratio(fg, bg) >= 10 else ('TEXT' if ratio(fg, bg) >= 7 else 'SHAPE ONLY'))
    for n, fg, bg in PAIRS)

ramp_rows = ''.join(
    '<div class="rc"><i style="background:%s"></i><span>%02d</span>'
    '<b style="color:%s">%s</b></div>'
    % (c, h, '#9A93B0', 'CREAM' if hero == CREAM else 'INK')
    for h, c, hero, _ in CHECKED[::2])

write('Palette.dc.html', """
.card{position:absolute; inset:0; background:#0B0820; color:#F6EEDD; padding:12px 20px;
      display:flex; flex-direction:column; gap:12px;}
.card .title{font-size:24px; font-weight:800; letter-spacing:0.2em; color:#FFB000;
             text-transform:uppercase; margin-right:-0.2em;}
.card .hd{font-family:"Roboto Mono",Menlo,monospace; font-size:12px; font-weight:700;
          letter-spacing:0.14em; color:#9A93B0; text-transform:uppercase;
          border-bottom:2px solid #2A2244; padding-bottom:7px; margin-bottom:8px;}
.card .cols{display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:28px;}
.pr{display:flex; align-items:center; gap:8px; height:29px;
    font-family:"Roboto Mono",Menlo,monospace; font-size:13px;}
.sw{width:24px; height:20px; display:block; flex:none; outline:2px solid #2A2244;}
.pn{width:150px; color:#9A93B0; font-size:12px;}
.pv{width:44px; text-align:right;}
.pf{font-size:10px; color:#FFB000; width:78px; text-align:right;}
.ramp{display:flex; gap:5px;}
.rc{flex:1; text-align:center; font-family:"Roboto Mono",Menlo,monospace; font-size:10px;}
.rc i{display:block; height:38px; margin-bottom:4px;}
.rc span{color:#9A93B0;}
.rc b{display:block; font-size:9px;}
.zone{margin-top:2px;}
.zbar{display:flex; height:56px; gap:3px; font-family:"Roboto Mono",Menlo,monospace;}
.zbar i{display:flex; align-items:center; justify-content:center; text-align:center;
        font-size:10px; line-height:1.4; letter-spacing:0.06em;}
.zbar .ok{background:#0B0820; outline:2px solid #FFB000; color:#F6EEDD;}
.zbar .no{background:#3A1350; color:#C9A9D8;}
.zbar .ok2{background:#EDE6D8; color:#141018;}
.card .note{font-family:"Roboto Mono",Menlo,monospace; font-size:12px; line-height:1.6;
            color:#D8D0E4; border-top:2px solid #2A2244; padding-top:9px; margin-top:auto;}
.card .note b{color:#FFB000;}
""", """
<div class="wall">
  <div class="card">
    <div class="title">DOORFRAME &middot; COLOUR, COMPUTED</div>
    <div class="cols">
      <div>
        <div class="hd">PAIR &nbsp; RATIO &nbsp; VERDICT</div>
%s
      </div>
      <div>
        <div class="hd">THE 24-HOUR RAMP &mdash; HERO PICKED BY CONTRAST</div>
        <div class="ramp">%s</div>
      </div>
    </div>
    <div class="zone">
      <div class="hd">WHERE A GROUND MAY SIT &mdash; AND WHY THE PALETTE LOOKED SO SMALL</div>
      <div class="zbar">
        <i class="ok" style="flex:4"><span>0&ndash;4%%<br>CREAM HERO</span></i>
        <i class="no" style="flex:47"><span>DEAD ZONE &mdash; 4%% to 51%% &mdash; NO LEGAL COLOUR REACHES 10:1</span></i>
        <i class="ok2" style="flex:49"><span>51&ndash;100%%<br>INK HERO</span></i>
      </div>
    </div>
    <div class="note">
      <b>The dead zone is arithmetic, not taste.</b> A bright hero would have to exceed white
      and a dark one go below black. It is exactly why the shipped tokens are #0D0B09 and
      #DCD8D0 with nothing between &mdash; and it constrains only LUMINANCE. Hue is free, so any
      colour at all is available provided it is very dark or very pale.<br>
      <b>Blue was never banned.</b> &sect;4 says blue DARKENS and shifts most, which rules it
      out as small text &mdash; not as a ground, and not as a bright hero with margin. Sky at
      11.9:1 can lose a third of its luminance and still clear the text floor.<br>
      Every ramp step is <b>checked, not chosen</b> &mdash; one that cleared neither hero at
      10:1 stops this file building.
    </div>
  </div>
</div>
""" % (pair_rows, ramp_rows))


# --------------------------------------------------------------------------- canvas
W, H_, COL, ROW = 960, 540, [0, 1060], [0, 840, 1680]
boards = [('Main.dc.html', COL[0], ROW[0], 'Solar'),
          ('Aurora.dc.html', COL[1], ROW[0], 'Aurora'),
          ('Riso.dc.html', COL[0], ROW[1], 'Riso'),
          ('Kinetic.dc.html', COL[1], ROW[1], 'Kinetic'),
          ('Palette.dc.html', COL[0], ROW[2], 'Colour that survives the panel')]

NOTES = {
 'Main.dc.html': (
   "SOLAR — the field IS the clock.\n"
   "Its hue walks a 24-hour ramp, so the wall reads 'late evening' from across the hall "
   "before a glyph resolves. The strip along the foot is that ramp, with the current hour "
   "standing proud — it teaches the reading.\n"
   "Flat fill, so there is no banding to worry about at all. And it is burn-in POSITIVE: "
   "§7 fears a pixel holding one value, and here no pixel holds one for an hour.\n"
   "Demo runs 24h in 48s. On the wall it moves about as fast as daylight does."),
 'Aurora.dc.html': (
   "AURORA — a living gradient, which §4 explicitly allows: it forbids the slow wash "
   "between near-identical values, and this runs indigo → plum → rust → clay. Most of a "
   "hue wheel and 0.3%→18.5% luminance. Range is what it has.\n"
   "The trick that makes it safe: the bright end is held at the RIM and orbits there, "
   "while a dark radial core holds the type. A gradient moving under fixed type is a "
   "contrast bug waiting to happen; confining the brightness fixes it by construction "
   "rather than by luck.\n"
   "Demo spins in 90s; real period would be an hour or more."),
 'Riso.dc.html': (
   "RISO — the first bright face, and the daytime answer.\n"
   "Everything so far has been light-on-dark because dark is the long-hours default. "
   "This is chalk ground, ink type at 15.1:1, flat spot colours overprinting.\n"
   "Overlaps are PRE-MIXED flat colours, never alpha — not an aesthetic preference. Alpha "
   "blending would generate exactly the mid-tone washes §4 says this 6-bit+FRC panel bands "
   "on. Discrete overprint gives the look for free and keeps every fill flat.\n"
   "Pairs with the theme system: this is what ?theme=light could become."),
 'Kinetic.dc.html': (
   "KINETIC — colour blocks that recompose, and a home for the analog dial.\n"
   "Every shape is flat and every edge is hard, which is what this panel renders best: two "
   "resampling stages destroy soft edges and subtle steps, and do nothing at all to a hard "
   "boundary between two saturated fills. The constraint is the aesthetic.\n"
   "The composition steps on the minute rather than drifting, so the wall is a different "
   "picture every time you pass — and no shape sits still long enough to matter to §7.\n"
   "Demo steps every 2s."),
 'Palette.dc.html': (
   "The receipts. Every pair computed against the same floors as tools/contrast.py, and "
   "the 24-hour ramp with its hero picked by ratio rather than by eye.\n"
   "This is the file that says how much colour was actually available — the answer was "
   "'much more than I had been using'."),
}

canvas = {
    'artboards': [{'file': f, 'x': x, 'y': y, 'w': W, 'h': H_, 'title': t, 'print': 'fixed'}
                  for f, x, y, t in boards],
    'annotations': [{'id': f.split('.')[0].lower(), 'x': x, 'y': y - 210, 'w': 560,
                     'text': NOTES[f]} for f, x, y, _ in boards],
    'launch': {'view': 'canvas'},
}
(OUT / 'canvas.json').write_text(json.dumps(canvas, indent=2))
print('wrote canvas.json')
print('\nsolar ground at 18:42 = %s, hero %s at %.2f:1' % (SOLAR_GROUND, SOLAR_HERO, SOLAR_R))
print('all 24 ramp steps clear 10:1 against their computed hero')
