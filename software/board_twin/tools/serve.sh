#!/bin/bash
# Serve the board test on http://localhost:8695 and open it in Chrome (Web Serial needs Chrome or Edge, and
# localhost or https). Ctrl+C stops the server.
cd "$(dirname "$0")/../web" || exit 1
( sleep 1; open -a "Google Chrome" "http://localhost:8695" 2>/dev/null || open "http://localhost:8695" ) &
exec python3 -m http.server 8695 --bind 127.0.0.1
