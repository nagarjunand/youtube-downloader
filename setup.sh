#!/bin/bash
# Setup script for Streamlit Cloud

echo "Installing FFmpeg if available..."
apt-get update && apt-get install -y ffmpeg 2>/dev/null || echo "FFmpeg installation failed, using fallback"

echo "Setting up Python environment..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete!"