@echo off
REM YouTube Downloader - Startup Script for Windows

echo Starting YouTube Downloader...

REM Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH.
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

REM Check Python version
for /f "tokens=2" %%i in ('python -c "import sys; print(sys.version)"') do set PYTHON_VERSION=%%i
for /f "tokens=1,2 delims=." %%a in ("%PYTHON_VERSION%") do (
    set MAJOR=%%a
    set MINOR=%%b
)

if %MAJOR% lss 3 (
    echo Python 3.8 or higher is required. Found version %PYTHON_VERSION%
    pause
    exit /b 1
)

if %MAJOR% equ 3 if %MINOR% lss 8 (
    echo Python 3.8 or higher is required. Found version %PYTHON_VERSION%
    pause
    exit /b 1
)

REM Check if virtual environment exists, create if not
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

REM Check if FFmpeg is installed
where ffmpeg >nul 2>nul
if %errorlevel% neq 0 (
    echo WARNING: FFmpeg is not installed or not in PATH.
    echo FFmpeg is required for video processing.
    echo Please install FFmpeg:
    echo   1. Download from https://ffmpeg.org/download.html
    echo   2. Extract to a folder (e.g., C:\ffmpeg)
    echo   3. Add the bin folder to your system PATH
    echo   4. Restart command prompt
    echo.
    set /p CONTINUE="Continue without FFmpeg? (y/n): "
    if /i not "%CONTINUE%"=="y" (
        pause
        exit /b 1
    )
) else (
    for /f "delims=" %%i in ('ffmpeg -version 2^>^&1 ^| findstr /i "version"') do set FFMPEG_VERSION=%%i
    echo FFmpeg is available: %FFMPEG_VERSION%
)

REM Create downloads directory if it doesn't exist
if not exist "downloads" mkdir downloads

REM Start the application
echo Starting YouTube Downloader...
echo The application will open in your default browser.
echo If it doesn't open automatically, go to: http://localhost:8501
echo.
echo Press Ctrl+C to stop the application.
echo.

streamlit run app.py

REM Deactivate virtual environment on exit
call venv\Scripts\deactivate.bat
echo YouTube Downloader stopped.
pause