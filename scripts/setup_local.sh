#!/usr/bin/env bash
set -euo pipefail

failures=()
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

for tool in pdflatex pdftotext pdfinfo; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    failures+=("$tool is missing (install TeX Live and Poppler; see docs/TESTING.md).")
  fi
done

if ((${#failures[@]})); then
  printf 'Local setup cannot continue:\n' >&2
  printf ' - %s\n' "${failures[@]}" >&2
  printf '\nInstall the pinned runtimes in .ruby-version, .node-version, and .python-version, then install TeX Live/Poppler before retrying.\n' >&2
  exit 1
fi

printf 'Installing locked Ruby, Python, and Node dependencies...\n'
bundle install
python3 -m pip install --requirement requirements-cv.txt
npm ci

printf 'Installing the Playwright browsers and Linux libraries...\n'
npx playwright install --with-deps chromium firefox webkit
printf 'Local toolchain setup complete.\n'
