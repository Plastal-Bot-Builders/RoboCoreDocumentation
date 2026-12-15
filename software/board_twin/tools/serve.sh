#!/bin/bash
# Serve the board test on http://localhost:8695 and open it in Chrome (Web Serial needs Chrome or Edge, and
# localhost or https). Ctrl+C stops the server. serve.py turns the browser's caching off, so a reload always shows
# the files on disk.
here="$(cd "$(dirname "$0")" && pwd)" || exit 1
( sleep 1; open -a "Google Chrome" "http://localhost:8695" 2>/dev/null || open "http://localhost:8695" ) &
exec python3 "$here/serve.py" 8695
