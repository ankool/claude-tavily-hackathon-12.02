#!/usr/bin/env bash
# Checks tools, keys and API reachability. Never prints a key. Uses free endpoints only.
set -u
cd "$(dirname "$0")/.."
fail=0
ok()  { echo "  ok    $1"; }
bad() { echo "  FAIL  $1"; fail=1; }

# Read one value from the environment or .env without executing the file.
val() {
  local v="${!1:-}"
  if [ -z "$v" ] && [ -f .env ]; then
    v=$(grep -E "^$1=" .env | tail -1 | cut -d= -f2- | tr -d "\"'\r")
  fi
  printf '%s' "$v"
}

# The header goes through stdin so the key never shows in the process list.
status() {
  printf 'header = "%s"\n' "$2" |
    curl -s -o /dev/null -m 15 -w '%{http_code}' -K - -H 'anthropic-version: 2023-06-01' "$1"
}

echo "Tools"
for t in node npm git uv; do
  command -v "$t" >/dev/null && ok "$t" || bad "$t not installed"
done
node -e 'process.exit(+process.versions.node.split(".")[0] >= 22 ? 0 : 1)' 2>/dev/null &&
  ok "node >= 22" || bad "node 22 or newer required"

echo "Backend"
(cd apps/api && uv run --quiet --locked python -c 'import sys, pyexpat, anthropic, tavily, fastapi; assert sys.version_info >= (3, 14)') &&
  ok "Python 3.14 environment matches uv.lock" || bad "backend environment broken (run: cd apps/api && uv sync)"

echo "Keys"
tk=$(val TAVILY_API_KEY)
if [ -z "$tk" ]; then
  bad "TAVILY_API_KEY not set (add it to .env)"
else
  code=$(status https://api.tavily.com/usage "Authorization: Bearer $tk")
  [ "$code" = 200 ] && ok "Tavily key accepted" || bad "Tavily check returned HTTP $code"
fi

ak=$(val ANTHROPIC_API_KEY)
if [ -n "$ak" ]; then
  code=$(status https://api.anthropic.com/v1/models "x-api-key: $ak")
  [ "$code" = 200 ] && ok "Anthropic key accepted" || bad "Anthropic check returned HTTP $code"
elif command -v ant >/dev/null; then
  echo "  --    no ANTHROPIC_API_KEY; check your sign-in with: ant auth status"
else
  bad "no Anthropic credential (run 'ant auth login' or set ANTHROPIC_API_KEY in .env)"
fi

exit $fail
