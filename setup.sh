#!/bin/bash
# Setup script for Streamlit Cloud

echo "=== YouTube Downloader Setup ==="

# Install system dependencies for Pillow (needed for Python 3.14)
echo "Installing system dependencies for Pillow..."
apt-get update > /dev/null 2>&1
apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    libtiff-dev \
    libwebp-dev \
    libopenjp2-7-dev \
    libfreetype6-dev \
    > /dev/null 2>&1 && echo "✓ System dependencies installed" || echo "⚠ Some dependencies failed"

# Install FFmpeg if available
echo "Installing FFmpeg..."
apt-get install -y ffmpeg > /dev/null 2>&1 && echo "✓ FFmpeg installed" || echo "⚠ FFmpeg not available (using fallback)"

# Upgrade pip first
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --no-cache-dir -r requirements.txt > /dev/null 2>&1 && echo "✓ Python dependencies installed" || {
    echo "⚠ First attempt failed, trying alternative approach..."
    # Try installing packages one by one
    pip install --no-cache-dir streamlit==1.40.0 > /dev/null 2>&1
    pip install --no-cache-dir yt-dlp==2026.10.26 > /dev/null 2>&1
    pip install --no-cache-dir pillow==10.4.0 > /dev/null 2>&1
}

echo "=== Setup Complete ==="
echo "Note: If deployment failed, try deploying with Python 3.11 instead of 3.14"