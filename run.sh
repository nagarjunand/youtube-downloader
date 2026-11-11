#!/bin/bash

# YouTube Downloader - Startup Script for macOS/Linux

echo "Starting YouTube Downloader..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
# Parse major and minor version numbers
MAJOR_VERSION=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR_VERSION=$(echo $PYTHON_VERSION | cut -d. -f2)

# Check if Python version is 3.8 or higher
if [ $MAJOR_VERSION -eq 3 ] && [ $MINOR_VERSION -ge 8 ]; then
    echo "✓ Python version: $PYTHON_VERSION"
else
    echo "Python 3.8 or higher is required. Found version $PYTHON_VERSION"
    exit 1
fi

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if FFmpeg is installed
if ! command -v ffmpeg &> /dev/null; then
    echo "WARNING: FFmpeg is not installed or not in PATH."
    echo "FFmpeg is required for video processing."
    echo "Please install FFmpeg:"
    echo "  macOS: brew install ffmpeg"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  Windows: Download from https://ffmpeg.org/download.html"
    echo ""
    read -p "Continue without FFmpeg? (y/n): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "FFmpeg is available: $(ffmpeg -version | head -n 1)"
fi

# Create downloads directory if it doesn't exist
mkdir -p downloads

# Start the application
echo "Starting YouTube Downloader..."
echo "The application will open in your default browser."
echo "If it doesn't open automatically, go to: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the application."

streamlit run app.py

# Deactivate virtual environment on exit
deactivate
echo "YouTube Downloader stopped."