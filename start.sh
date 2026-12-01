#!/usr/bin/env bash
# Guided first run, then the same commands as `python3 -m remover`.
set -euo pipefail
cd "$(dirname "$0")"
exec python3 -m remover "$@"
