#!/usr/bin/env bash
set -euo pipefail

failures=()
mode="full"
case "${1:-}" in
  "") ;;
  --non-browser) mode="non-browser" ;;
  -h|--help)
    printf 'Usage: bash scripts/setup_local.sh [--non-browser]\n'
    printf 'Default installs pinned dependencies and Playwright browsers/system libraries.\n'
    printf '--non-browser installs pinned Ruby, Python, and Node dependencies only; it never invokes sudo or installs system/browser packages.\n'
    exit 0
    ;;
  *) printf 'Unknown setup option: %s\nUsage: bash scripts/setup_local.sh [--non-browser]\n' "$1" >&2; exit 2 ;;
esac
check_version() {
  local label="$1" command="$2" expected="$3" pattern="$4"
  if ! command -v "$command" >/dev/null 2>&1; then
    failures+=("$label is missing (expected $expected).")
    return
  fi
  local actual
  actual=$("$command" --version 2>&1 | head -n 1)
  if ! [[ "$actual" =~ $pattern ]]; then
    failures+=("$label version is '$actual'; expected $expected.")
  fi
}

check_version "Ruby" ruby "3.2.x" '^ruby 3\.2\.'
check_version "Node.js" node "22.x" '^v22\.'
check_version "Python" python3 "3.12.x" '^Python 3\.12\.'

if [[ "$mode" == "full" ]]; then
  for tool in pdflatex pdftotext pdfinfo; do
    if ! command -v "$tool" >/dev/null 2>&1; then
      failures+=("$tool is missing (install TeX Live and Poppler; see docs/TESTING.md).")
    fi
  done
fi

if ((${#failures[@]})); then
  printf 'Local setup cannot continue:\n' >&2
  printf ' - %s\n' "${failures[@]}" >&2
  printf '\nInstall the pinned runtimes in .ruby-version, .node-version, and .python-version, then install TeX Live/Poppler before retrying.\n' >&2
  exit 1
fi

if [[ "$mode" == "non-browser" ]]; then
  printf 'Non-browser setup selected: no system package installation or browser installation will run.\n'
  printf 'Installing locked Ruby, Python, and Node dependencies...\n'
else
  printf 'Installing locked Ruby, Python, and Node dependencies...\n'
fi
bundle install
python3 -m pip install --requirement requirements-cv.txt
npm ci

if [[ "$mode" == "full" ]]; then
  printf 'Installing the Playwright browsers and Linux libraries...\n'
  npx playwright install --with-deps chromium firefox webkit
  printf 'Full local toolchain setup complete.\n'
else
  printf 'Non-browser dependency setup complete. Strict Jekyll/PDF validation still requires TeX Live and Poppler; browser checks require the full setup or hosted CI.\n'
fi
