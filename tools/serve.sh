#!/usr/bin/env bash
# Serve doorframe locally. Opening index.html with file:// works, but a real HTTP
# origin is needed for localStorage to behave the way it will on the wall.
set -euo pipefail
cd "$(dirname "$0")/../public"
PORT="${1:-8080}"

cat <<TXT
doorframe -> http://localhost:$PORT

  /                  the wall page, as the STB sees it
  /?dev=1            diagnostics: viewport, scale, chromium version, uptime,
                     drift, plus the frame rects that reveal overscan
  /?theme=light      light palette
  /?theme=auto       by-clock (light 07:00-19:30)
  /?dev=1&theme=light

Test at three sizes (DevTools > device toolbar > Responsive):
  1366x768   the panel's native resolution
  1280x720   what the STB most likely outputs
  980x551    the no-viewport-meta failure case; the layout must survive it

Note: automatic reloads are suppressed while dev=1, so a soak test needs the
plain URL.

Ctrl-C to stop.
TXT

exec python3 -m http.server "$PORT"
