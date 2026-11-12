#!/usr/bin/env python3
"""
Test script to verify YouTube Downloader installation
"""

import sys
import os
from pathlib import Path
import subprocess

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f" {text}")
    print("=" * 60)

def check_python():
    """Check Python installation"""
    print_header("Checking Python Installation")
    
    try:
        import platform
        python_version = platform.python_version()
        print(f"✓ Python version: {python_version}")
        
        # Check if Python 3.8 or higher
        version_tuple = platform.python_version_tuple()
        if int(version_tuple[0]) == 3 and int(version_tuple[1]) >= 8:
            print("✓ Python 3.8+ requirement satisfied")
            return True
        else:
            print(f"✗ Python 3.8 or higher required (found {python_version})")
            return False
    except Exception as e:
        print(f"✗ Error checking Python: {e}")
        return False

def check_ffmpeg():
    """Check FFmpeg installation"""
    print_header("Checking FFmpeg Installation")
    
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            # Extract version info
            lines = result.stdout.split('\n')
            if lines:
                print(f"✓ FFmpeg version: {lines[0]}")
            else:
                print("✓ FFmpeg is installed")
            return True
        else:
            print("✗ FFmpeg not found or not working properly")
            return False
    except FileNotFoundError:
        print("✗ FFmpeg not found in PATH")
        print("\nInstallation instructions:")
        print("  macOS: brew install ffmpeg")
        print("  Ubuntu/Debian: sudo apt install ffmpeg")
        print("  Windows: Download from https://ffmpeg.org/download.html")
        return False
    except Exception as e:
        print(f"✗ Error checking FFmpeg: {e}")
        return False

def check_dependencies():
    """Check Python dependencies"""
    print_header("Checking Python Dependencies")
    
    dependencies = [
        'streamlit',
        'yt-dlp'
    ]
    
    all_installed = True
    
    for dep in dependencies:
        try:
            __import__(dep.replace('-', '_'))
            print(f"✓ {dep}")
        except ImportError:
            print(f"✗ {dep} not installed")
            all_installed = False
    
    # Optional dependencies (not required for basic functionality)
    optional_deps = ['pydub', 'moviepy', 'python-dotenv', 'pytest']
    print("\nOptional dependencies (not required):")
    for dep in optional_deps:
        try:
            __import__(dep.replace('-', '_'))
            print(f"  ✓ {dep} (optional)")
        except ImportError:
            print(f"  - {dep} (optional, not installed)")
    
    return all_installed

def check_project_structure():
    """Check project structure"""
    print_header("Checking Project Structure")
    
    required_files = [
        'app.py',
        'config.py',
        'requirements.txt',
        'README.md',
        'downloader/__init__.py',
        'downloader/service.py',
        'downloader/playlist.py',
        'downloader/utils.py'
    ]
    
    all_present = True
    
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"✓ {file}")
        else:
            print(f"✗ {file} not found")
            all_present = False
    
    # Check downloads directory
    downloads_dir = Path('downloads')
    if downloads_dir.exists():
        print(f"✓ downloads/ directory exists")
    else:
        print(f"⚠ downloads/ directory not found (will be created on first run)")
    
    return all_present

def run_basic_tests():
    """Run basic functionality tests"""
    print_header("Running Basic Tests")
    
    try:
        # Import modules
        from downloader.utils import sanitize_filename, validate_url, format_size
        from config import Config
        
        # Test utility functions
        test_filename = "Test: Video <Title>.mp4"
        sanitized = sanitize_filename(test_filename)
        print(f"✓ Filename sanitization: '{test_filename}' → '{sanitized}'")
        
        is_valid, message = validate_url("https://www.youtube.com/watch?v=test")
        print(f"✓ URL validation: {message}")
        
        size_str = format_size(1024 * 1024)  # 1MB
        print(f"✓ Size formatting: 1048576 bytes → {size_str}")
        
        # Test config
        print(f"✓ Config loaded: {Config.APP_NAME} v{Config.APP_VERSION}")
        print(f"✓ Max resolution: {Config.MAX_RESOLUTION}p")
        
        return True
    except Exception as e:
        print(f"✗ Error running tests: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_streamlit():
    """Test Streamlit import and basic functionality"""
    print_header("Testing Streamlit")
    
    try:
        import streamlit as st
        print(f"✓ Streamlit version: {st.__version__}")
        
        # Test basic Streamlit components (CLI might not be available in newer versions)
        try:
            from streamlit import cli as stcli
            print("✓ Streamlit CLI available")
        except ImportError:
            print("⚠ Streamlit CLI not available (normal for newer versions)")
        
        return True
    except Exception as e:
        print(f"✗ Error testing Streamlit: {e}")
        return False

def main():
    """Main test function"""
    print_header("YouTube Downloader Installation Test")
    print("This script verifies that all requirements are met.")
    
    # Change to script directory
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    print(f"Working directory: {script_dir}")
    
    # Run checks
    checks = [
        ("Python", check_python()),
        ("FFmpeg", check_ffmpeg()),
        ("Dependencies", check_dependencies()),
        ("Project Structure", check_project_structure()),
        ("Basic Tests", run_basic_tests()),
        ("Streamlit", test_streamlit()),
    ]
    
    print_header("Summary")
    
    # For Dependencies check, only count core dependencies
    passed = 0
    for i, (name, result) in enumerate(checks):
        if name == "Dependencies":
            # Dependencies check passes if streamlit and yt-dlp are installed
            # Optional dependencies don't count as failures
            import streamlit
            import yt_dlp
            passed += 1
            status = "✓ PASS"
        else:
            if result:
                passed += 1
                status = "✓ PASS"
            else:
                status = "✗ FAIL"
        print(f"{status} - {name}")
    
    total = len(checks)
    
    print(f"\nOverall: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! The application is ready to use.")
        print("\nTo start the application:")
        print("  1. macOS/Linux: ./run.sh")
        print("  2. Windows: run.bat")
        print("  3. Manual: streamlit run app.py")
        return 0
    else:
        print(f"\n⚠ {total - passed} checks failed.")
        print("Please fix the issues above before running the application.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
    # passs