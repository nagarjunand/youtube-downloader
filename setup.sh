#!/bin/bash
# Setup script for Streamlit Cloud

echo "Installing system dependencies for Pillow..."
apt-get update && apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    libtiff-dev \
    libwebp-dev \
    libopenjp2-7-dev \
    libffi-dev \
    libfreetype6-dev \
    2>/dev/null || echo "Some system dependencies failed to install"

echo "Installing FFmpeg if available..."
apt-get install -y ffmpeg 2>/dev/null || echo "FFmpeg installation failed, using fallback"

echo "Setting up Python environment..."
pip install --upgrade pip
pip install --no-cache-dir -r requirements.txt

echo "Setup complete!"