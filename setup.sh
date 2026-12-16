#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")"
base="$(pwd -P)"
if [ ! -f "$base/home/isolated-runtime-approved" ]; then
  echo "Setup paused. Use an approved, isolated runtime." >&2
  exit 1
fi
revision=3158e0779add50282a6fa69e16e4eb2a26a9a623
if [ ! -d hermes ]; then
  git clone --depth 1 --branch v1.0.4 https://github.com/NousResearch/hermes-agent.git hermes
fi
if [ -d hermes/.git ]; then
  test "$(git -C hermes rev-parse HEAD)" = "$revision" || { echo "Unexpected Hermes revision" >&2; exit 1; }
  git -C hermes diff --quiet HEAD -- || { echo "Local Hermes modifications found" >&2; exit 1; }
else
  echo "Expected the verified Hermes checkout under hermes/" >&2
  exit 1
fi
mkdir -p home/memories cache python
export UV_PYTHON_INSTALL_DIR="$base/python" UV_CACHE_DIR="$base/cache" UV_PROJECT_ENVIRONMENT="$base/venv" HERMES_HOME="$base/home"
manager=uv
if [ -x ./uv ]; then manager="$base/uv"; fi
"$manager" python install 3.14 --no-bin
"$manager" sync --directory hermes --frozen --no-dev --extra mcp --python 3.14
for file in SOUL.md config.yaml; do
  if [ -e "home/$file" ] && ! cmp -s "$file" "home/$file"; then
    echo "Review local differences in home/$file before updating." >&2
    exit 1
  fi
  cp "$file" "home/$file"
done
