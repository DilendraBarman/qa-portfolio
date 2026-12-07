#!/usr/bin/env bash
# Starts an Appium server, waits until it's ready, runs the tests, then stops it.
# Used by GitHub Actions; also works locally once an emulator is running.
set -euo pipefail

appium --log-level warn > appium.log 2>&1 &
APPIUM_PID=$!
trap 'kill "$APPIUM_PID" 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
  if curl -sf http://127.0.0.1:4723/status > /dev/null; then
    echo "Appium is ready"
    break
  fi
  sleep 2
done

pytest "$@"   # HTML + JUnit reports go to reports/ (set in pytest.ini)
