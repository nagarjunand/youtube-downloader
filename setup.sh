#!/bin/bash
# Setup script for Streamlit Cloud

echo "=== YouTube Downloader Setup ==="

# CRITICAL: Install system dependencies for Pillow
# Python 3.14 requires these for Pillow compilation
echo "Installing system dependencies for Pillow..."
apt-get update > /dev/null 2>&1
apt-get install -y \
    libjpeg-dev \
    zlib1g-dev \
    > /dev/null 2>&1 && echo "✓ Pillow dependencies installed" || echo "⚠ Pillow dependencies failed"

# Try to install FFmpeg
echo "Installing FFmpeg..."
apt-get install -y ffmpeg > /dev/null 2>&1 && echo "✓ FFmpeg installed" || echo "⚠ FFmpeg not available"

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install Python packages
echo "Installing Python packages..."
pip install --no-cache-dir streamlit==1.40.0 yt-dlp==2026.10.26 > /dev/null 2>&1 && echo "✓ Packages installed" || {
    echo "⚠ Installation failed"
    echo "Most likely cause: Pillow compilation issue with Python 3.14"
    echo "Solution: Re-deploy with Python 3.11 in Advanced Settings"
}

echo "=== Setup Complete ==="