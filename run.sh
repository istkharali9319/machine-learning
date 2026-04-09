#!/usr/bin/env bash
# Run the app with the project venv and exclude venv from file watching to avoid inotify limit.
cd "$(dirname "$0")"
./venv/bin/uvicorn app.main:app --reload --reload-exclude 'venv/*' --reload-exclude '.git/*' --port 8001
