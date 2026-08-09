#!/usr/bin/env bash
set -euo pipefail

echo "Setting up AI Automation Integration Hub..."

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example — fill in your credentials before running."
fi

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

echo "Setup complete. Run 'source .venv/bin/activate && uvicorn src.main:app --reload' to start the API."
