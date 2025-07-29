#!/bin/bash

# Start the Flutter web app in the background
echo "Starting Flutter web app on port 9001..."
flutter run -d web-server --web-port=9001 &

# Wait for a few seconds to ensure the server has started
sleep 10

# Start cloudflared tunnel
echo "Creating cloudflared tunnel..."
cloudflared tunnel --url http://localhost:9001
