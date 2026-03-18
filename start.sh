#!/bin/bash
set -e
echo "Starting Real-Time IoT Data Visualizer..."
uvicorn app:app --host 0.0.0.0 --port 9102 --workers 1
