#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"

python=.venv/bin/python
if [[ ! -x "$python" ]]; then
    echo "Creating Python virtual environment..."
    if ! python3 -m venv .venv; then
        echo "Install Python 3.10 or newer with venv support (python3-venv on Ubuntu)." >&2
        exit 1
    fi
fi

if ! "$python" -c 'import sys; sys.exit(sys.version_info < (3, 10) or sys.prefix == sys.base_prefix)'; then
    echo "Check that .venv uses Python 3.10 or newer." >&2
    exit 1
fi

echo "Checking Python dependencies..."
"$python" -m pip --disable-pip-version-check install -q -r requirements.txt
"$python" scripts/create_dirs.py

if [[ ${1:-} == --setup ]]; then
    echo "Setup complete."
    exit 0
fi

exec "$python" scripts/main.py
