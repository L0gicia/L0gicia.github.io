#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"
log="$tmp/invocations"

cat >"$tmp/bin/ruby" <<'EOF'
#!/usr/bin/env bash
echo "ruby $*" >>"$MODE_LOG"
if [[ "${1:-}" == "--version" ]]; then echo 'ruby 3.2.9'; fi
EOF
cat >"$tmp/bin/node" <<'EOF'
#!/usr/bin/env bash
echo "node $*" >>"$MODE_LOG"
if [[ "${1:-}" == "--version" ]]; then echo 'v22.24.0'; fi
EOF
cat >"$tmp/bin/python3" <<'EOF'
#!/usr/bin/env bash
echo "python3 $*" >>"$MODE_LOG"
if [[ "${1:-}" == "--version" ]]; then echo 'Python 3.12.1'; fi
EOF
cat >"$tmp/bin/bundle" <<'EOF'
#!/usr/bin/env bash
echo "bundle $*" >>"$MODE_LOG"
EOF
cat >"$tmp/bin/npm" <<'EOF'
#!/usr/bin/env bash
echo "npm $*" >>"$MODE_LOG"
EOF
cat >"$tmp/bin/npx" <<'EOF'
#!/usr/bin/env bash
echo "npx $*" >>"$MODE_LOG"
EOF
cat >"$tmp/bin/pdflatex" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
cat >"$tmp/bin/pdftotext" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
cat >"$tmp/bin/pdfinfo" <<'EOF'
#!/usr/bin/env bash
exit 0
EOF
chmod +x "$tmp/bin/"*
export PATH="$tmp/bin:$PATH"
export MODE_LOG="$log"

bash "$root/scripts/setup_local.sh" --non-browser
if rg -q 'npx|sudo|apt|playwright install' "$log"; then
  echo 'Non-browser mode invoked a browser or package privilege command.' >&2
  exit 1
fi
for expected in 'bundle install' 'python3 -m pip install --requirement requirements-cv.txt' 'npm ci'; do
  if ! rg -F -q "$expected" "$log"; then
    echo "Non-browser mode omitted: $expected" >&2
    exit 1
  fi
done

: >"$log"
bash "$root/scripts/setup_local.sh"
if ! rg -F -q 'npx playwright install --with-deps chromium firefox webkit' "$log"; then
  echo 'Full default mode did not request all pinned browsers and Linux dependencies.' >&2
  exit 1
fi
echo 'Setup mode selection passed: unprivileged mode excludes browser/system setup; default mode retains it.'
