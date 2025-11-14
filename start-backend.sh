#!/bin/bash

cd backend

# Install dependencies using uv
echo "Installing dependencies with uv..."
uv sync

# Run the server using uv
echo "Starting backend server on http://localhost:8000"
uv run python main.py
