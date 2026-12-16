#!/bin/bash
set -eu
umask 077
base="$(cd "$(dirname "$0")" && pwd -P)"
if [ ! -f "$base/home/isolated-runtime-approved" ]; then
  echo "Eve is paused. Use an approved, isolated runtime." >&2
  exit 1
fi
cd "$base/work"
if [ ! -x "$base/venv/bin/hermes" ]; then
  echo "Run ./setup.sh from the Eve checkout first." >&2
  exit 1
fi
exec /usr/bin/env -i HOME="$HOME" USER="$USER" HERMES_HOME="$base/home" PATH="$base/venv/bin:/usr/bin:/bin:/usr/sbin:/sbin" LANG=en_US.UTF-8 TERM="${TERM:-xterm-256color}" "$base/venv/bin/hermes" --cli chat --provider openai-codex --model gpt-6.1-terra --toolsets memory,session_search,todo,search "$@"
