#!/usr/bin/env bash
set -e
export PYTHONPATH=.
uvicorn app.server.api:app --reload --port 8000
