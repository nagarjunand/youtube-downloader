# QUICK FIX: Streamlit Cloud Deployment Error

## The Problem
You're getting: `ERROR: Failed building wheel for pillow`

## The Cause
Streamlit Cloud uses **Python 3.14** by default. Pillow needs to compile from source on Python 3.14, which requires system libraries that aren't available.

## The Solution (2 options):

### Option 1: Use Python 3.11 (RECOMMENDED)
1. Delete your current Streamlit Cloud app
2. Create new app
3. In "Advanced settings", select **"Python 3.11"**
4. Deploy

### Option 2: Try different Pillow version
Edit `requirements.txt`:
```txt
streamlit==1.40.0
yt-dlp==2026.10.26
pillow==12.0.0  # Try latest version
```

Then re-deploy.

## Why Python 3.11 works:
- Has pre-built Pillow wheels
- No compilation needed
- Faster deployment
- More stable

## Files you need:
- `requirements.txt` (already updated)
- `setup.sh` (installs system dependencies)
- `app.py` (main application)
- `config.py` (configuration)

## Test locally first:
```bash
python test_deployment.py
python test_python311_compatibility.py
```

## Still stuck?
1. Check Streamlit Cloud logs
2. Make sure `setup.sh` is executable
3. Try deleting and re-creating the app
4. Contact Streamlit support about Python 3.14 issues

**Bottom line:** Use **Python 3.11** on Streamlit Cloud, not 3.14.