#!/usr/bin/env bash
set -euo pipefail

if [ -f uv.lock ]; then
  uv sync --frozen --group dev
else
  uv sync --group dev
fi
