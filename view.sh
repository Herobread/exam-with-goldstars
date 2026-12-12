#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
python3 state/tracker.py build-html >/dev/null

PORT="${PORT:-8765}"
URL="http://127.0.0.1:${PORT}/kindergarten_progress.html"

python3 -m http.server "$PORT" --bind 127.0.0.1 --directory state >/dev/null 2>&1 &
SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT

if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL" >/dev/null 2>&1 &
elif command -v open >/dev/null 2>&1; then
  open "$URL"
fi

echo "⭐ Kindergarten Gold Star Chart is LIVE!"
echo "🖍️  Open: $URL"
echo "✨ Auto-reloads every 1.5s when state.json changes"
echo "🛑 Press Ctrl+C to put the crayons away"
wait "$SERVER_PID"
