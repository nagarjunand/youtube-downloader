#!/usr/bin/env python3
"""
Test script to verify deployment compatibility
"""

import sys
import os

def test_python_version():
    """Test Python version compatibility"""
    print("Testing Python version compatibility...")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    # Check if Python 3.11 or higher
    if version.major == 3 and version.minor >= 11:
        print("✓ Python 3.11+ (compatible with yt-dlp 2026+)")
        return True
    elif version.major == 3 and version.minor >= 10:
        print("⚠ Python 3.10 (yt-dlp 2026+ may not be fully compatible)")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor} is too old")
        return False

def test_imports():
    """Test if required imports work"""
    print("\nTesting imports...")
    
    imports_to_test = [
        ('streamlit', 'st'),
        ('yt_dlp', 'YoutubeDL'),
        ('PIL', 'Image'),
    ]
    
    all_imports_ok = True
    
    for module_name, attribute_name in imports_to_test:
        try:
            if attribute_name == 'st':
                import streamlit as st
                print(f"✓ {module_name} imported as {attribute_name}")
            elif attribute_name == 'YoutubeDL':
                import yt_dlp
                print(f"✓ {module_name} imported")
            elif attribute_name == 'Image':
                from PIL import Image
                print(f"✓ {module_name}.{attribute_name} imported")
        except ImportError as e:
            print(f"✗ Failed to import {module_name}: {e}")
            all_imports_ok = False
    
    return all_imports_ok

def test_cloud_environment():
    """Test if running in cloud environment"""
    print("\nTesting environment...")
    
    is_cloud = os.environ.get('STREAMLIT_CLOUD') is not None
    is_heroku = os.environ.get('DYNO') is not None
    
    if is_cloud:
        print("✓ Running on Streamlit Cloud")
        python_version = os.environ.get('PYTHON_VERSION', 'Unknown')
        print(f"  Python version from env: {python_version}")
        
        # Check Python version compatibility
        import sys
        actual_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        
        if actual_version == "3.14":
            print("⚠ WARNING: Python 3.14 detected - Pillow may fail to install")
            print("  Solution: Re-deploy with Python 3.11 in Advanced Settings")
        elif actual_version == "3.11":
            print("✓ Good: Python 3.11 detected - compatible with all packages")
        else:
            print(f"  Using Python {actual_version}")
            
    elif is_heroku:
        print("✓ Running on Heroku")
    else:
        print("✓ Running locally")
    
    # Check for /tmp directory (common in cloud environments)
    if os.path.exists('/tmp'):
        print("✓ /tmp directory available (cloud environment)")
    
    return is_cloud or is_heroku

def test_config():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        import config
        print(f"✓ Config loaded: {config.Config.APP_NAME} v{config.Config.APP_VERSION}")
        
        # Test download directory
        download_dir = config.Config.get_download_dir()
        print(f"✓ Download directory: {download_dir}")
        
        # Try to create directory
        os.makedirs(download_dir, exist_ok=True)
        print(f"✓ Can create directory: {os.path.exists(download_dir)}")
        
        return True
    except Exception as e:
        print(f"✗ Config error: {e}")
        return False

def main():
    """Main test function"""
    print("=" * 60)
    print("YouTube Downloader Deployment Compatibility Test")
    print("=" * 60)
    
    tests = [
        ("Python Version", test_python_version()),
        ("Imports", test_imports()),
        ("Environment", test_cloud_environment()),
        ("Configuration", test_config()),
    ]
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in tests if result)
    total = len(tests)
    
    for name, result in tests:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {name}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The app should deploy successfully.")
        print("\nIMPORTANT: When deploying to Streamlit Cloud:")
        print("1. Select Python 3.11 in Advanced Settings")
        print("2. Ensure setup.sh has execute permissions")
        print("3. Monitor deployment logs for any issues")
        return 0
    else:
        print(f"\n⚠ {total - passed} tests failed.")
        
        if not test_python_version():
            print("\nCRITICAL ISSUE: Python version incompatible!")
            print("Solution: Select Python 3.11 in Streamlit Cloud Advanced Settings")
        
        if not test_imports():
            print("\nDependency issue detected!")
            print("Solution: Check requirements.txt and ensure all packages support Python 3.11")
        
        return 1

if __name__ == "__main__":
    sys.exit(main())