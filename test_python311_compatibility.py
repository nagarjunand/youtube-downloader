#!/usr/bin/env python3
"""
Test if our requirements are compatible with Python 3.11
"""

import sys

def check_python_version():
    """Check if we're on Python 3.11"""
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor == 11:
        print("✓ Running Python 3.11 - optimal for Streamlit Cloud")
        return True
    elif version.major == 3 and version.minor == 14:
        print("⚠ Running Python 3.14 - may have Pillow build issues")
        print("  Recommendation: Use Python 3.11 on Streamlit Cloud")
        return False
    else:
        print(f"Running Python {version.major}.{version.minor}")
        return version.major == 3 and version.minor >= 11

def simulate_cloud_installation():
    """Simulate what would happen on Streamlit Cloud"""
    print("\nSimulating package installation...")
    print("=" * 50)
    
    packages = [
        ("streamlit", "1.40.0"),
        ("yt-dlp", "2026.10.26"),
        ("pillow", "10.4.0"),
    ]
    
    for package, version in packages:
        print(f"\nPackage: {package}=={version}")
        
        if package == "pillow":
            print("  Status: May need to build from source")
            print("  Issue: Requires zlib, libjpeg headers")
            print("  Solution: setup.sh installs system dependencies")
        elif package == "yt-dlp":
            print("  Status: Pure Python, should install quickly")
            print("  Compatibility: Requires Python ≥3.11")
        else:
            print("  Status: Should have pre-built wheels")
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("- yt-dlp: ✓ Compatible with Python 3.11+")
    print("- streamlit: ✓ Should have wheels")
    print("- pillow: ⚠ May need compilation (setup.sh helps)")

def main():
    print("Python 3.11 Compatibility Check")
    print("=" * 50)
    
    check_python_version()
    simulate_cloud_installation()
    
    print("\n" + "=" * 50)
    print("RECOMMENDED ACTION:")
    print("When deploying to Streamlit Cloud:")
    print("1. Click 'Advanced settings'")
    print("2. Select 'Python 3.11'")
    print("3. NOT 'Python 3.14' (default)")
    print("\nThis avoids Pillow compilation issues.")

if __name__ == "__main__":
    main()