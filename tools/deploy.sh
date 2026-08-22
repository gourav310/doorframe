#!/usr/bin/env bash
# Deploy public/ to Cloudflare Pages by direct upload. No git integration, no
# build step -- the site is one self-contained file.
#
# Requires auth once:  npx wrangler login
set -euo pipefail
cd "$(dirname "$0")/.."

# Deliberately not pinned to an account id. If the logged-in user can reach more
# than one account wrangler refuses to guess and prints the list -- set
# CLOUDFLARE_ACCOUNT_ID for that run rather than hardcoding one here, which is
# how this project previously ended up on the wrong account.
if [ -n "${CLOUDFLARE_ACCOUNT_ID:-}" ]; then
  export CLOUDFLARE_ACCOUNT_ID
fi

if ! npx --yes wrangler@latest whoami >/dev/null 2>&1; then
  echo "Not authenticated with Cloudflare."
  echo "Run this yourself (it opens a browser):  npx wrangler login"
  exit 1
fi

W="npx --yes wrangler@latest"

# Deploying to a project that does not exist prompts interactively, which fails
# in a script. Create it first if it is missing.
if ! $W pages project list 2>/dev/null | grep -qE '(^|[[:space:]])doorframe([[:space:]]|$)'; then
  echo "Pages project 'doorframe' not found -- creating it."
  $W pages project create doorframe --production-branch main
fi

echo "Deploying public/ to the 'doorframe' Pages project..."
$W pages deploy public --project-name doorframe --branch main

cat <<'TXT'

Point the STB at the deployment URL. Read ?dev=1 once, then use the plain URL.

  https://doorframe.pages.dev/
  https://doorframe.pages.dev/?dev=1

_headers sets Cache-Control: no-cache on index.html, so the daily 04:17 reload
picks up a new deploy without anyone touching the display.
TXT
