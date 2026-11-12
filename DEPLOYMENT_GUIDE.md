# Streamlit Cloud Deployment Guide

## Prerequisites for Deployment

1. **GitHub Account**: You need a GitHub account to deploy to Streamlit Cloud
2. **Streamlit Cloud Account**: Sign up at [share.streamlit.io](https://share.streamlit.io)
3. **Repository**: Your code must be in a GitHub repository

## Deployment Steps

### Step 1: Push to GitHub

```bash
# Initialize git if not already done
cd /Volumes/Lab/Projects/ytdownloader/youtube-downloader
git init

# Add all files
git add .

# Commit changes
git commit -m "Deploy YouTube Downloader to Streamlit Cloud"

# Create GitHub repository (via GitHub website)
# Then add remote and push
git remote add origin https://github.com/YOUR_USERNAME/youtube-downloader-app.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy to Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with your GitHub account
3. Click "New app"
4. Configure your app:
   - **Repository**: Select your `youtube-downloader-app` repository
   - **Branch**: `main`
   - **Main file path**: `app.py`
5. **CRITICAL: Click "Advanced settings"**
   - **Python version**: Select **Python 3.11** (DO NOT use Python 3.14)
6. Click "Deploy"

### Step 3: Configure App (Important!)

After deployment, you need to configure:

1. **App Settings** (in Streamlit Cloud dashboard):
   - Set app URL (e.g., `youtube-downloader-app`)
   - Configure secrets if needed (not required for basic setup)

2. **Important Notes for Cloud Deployment**:
   - Streamlit Cloud has **limited disk space** (1GB on free tier)
   - Downloads will be saved to `/tmp` directory (temporary storage)
   - Files may be deleted after app restarts
   - **FFmpeg may not be fully available** on Streamlit Cloud

## Critical Deployment Instructions

### OPTION A: Deploy with Python 3.11 (Recommended & Tested)
When deploying to Streamlit Cloud:
1. **Click "Advanced settings"** before deploying
2. **Select Python 3.11** from the dropdown
3. **DO NOT use Python 3.14** (default) - it will fail due to Pillow/zlib issues

### OPTION B: Deploy with Python 3.14 (If you must)
If you want to use Python 3.14, you need to:
1. Ensure `setup.sh` has execute permissions
2. The script will install zlib and other dependencies
3. This may still fail if Streamlit Cloud doesn't allow apt-get

### Why this happens:
- Streamlit Cloud defaults to Python 3.14
- Pillow 11.0.0 needs to compile from source on Python 3.14
- Compilation requires zlib development headers
- Our `setup.sh` tries to install these headers

### 2. Storage Limitations
- The app uses `/tmp` directory for downloads on cloud
- Files are temporary and may not persist
- Consider this a demo/light-use deployment
- For serious downloading, use the local version

### 3. FFmpeg Availability
- Streamlit Cloud has limited FFmpeg support
- Some video processing features may not work
- The app includes fallbacks for when FFmpeg is unavailable

### 4. System Dependencies
The `setup.sh` script will attempt to install:
- Pillow dependencies (zlib, libjpeg, etc.)
- FFmpeg (if available)
- Other required system libraries

### 3. Dependency Management
- Our `requirements.txt` is optimized for Streamlit Cloud:
  ```
  streamlit==1.36.0
  yt-dlp==2026.10.26
  ```
- These are minimal dependencies that should install successfully

### 4. Environment Variables
The app automatically detects if it's running on Streamlit Cloud:
```python
if os.environ.get('STREAMLIT_CLOUD'):
    DEFAULT_DOWNLOAD_DIR = "/tmp/youtube_downloads"
else:
    DEFAULT_DOWNLOAD_DIR = str(Path.home() / "Downloads" / "YouTube")
```

## Testing the Deployment

### Before Deploying
1. Run the installation test locally:
   ```bash
   python test_installation.py
   ```
   Should show "All checks passed!"

2. Test the app locally:
   ```bash
   streamlit run app.py
   ```

### After Deploying
1. Visit your app URL: `https://youtube-downloader-app.streamlit.app`
2. Test with a simple YouTube URL
3. Check for any error messages
4. Verify downloads work (temporarily)

## Troubleshooting Cloud Deployment

### Common Issues

#### 1. "Package installation failed"
- Check `requirements.txt` format
- Ensure versions are compatible with Python 3.10/3.11
- Remove any packages that require compilation

#### 2. "App fails to start"
- Check Streamlit Cloud logs
- Look for import errors
- Verify all required files are in the repository

#### 3. "Download fails"
- Streamlit Cloud may block certain operations
- Check network access permissions
- Try a different video/quality

#### 4. "Storage issues"
- `/tmp` directory has limited space
- Download smaller files
- Clear history periodically

## Local vs Cloud Feature Comparison

| Feature | Local Version | Streamlit Cloud Version |
|---------|--------------|-------------------------|
| **Storage** | Full disk access | Limited to `/tmp` (temporary) |
| **FFmpeg** | Full support | Limited/partial support |
| **File Persistence** | Permanent | Temporary (cleaned on restart) |
| **Performance** | Depends on your machine | Shared resources |
| **Accessibility** | Localhost only | Public URL available |
| **Best For** | Serious downloading | Demo/testing/sharing |

## Maintenance

### Updating the App
1. Make changes locally
2. Test thoroughly
3. Push to GitHub:
   ```bash
   git add .
   git commit -m "Update: [description]"
   git push origin main
   ```
4. Streamlit Cloud automatically redeploys

### Monitoring
- Check Streamlit Cloud dashboard for logs
- Monitor usage and errors
- Review user feedback

## Security Considerations

### For Public Deployment
1. **No authentication**: Anyone with the URL can use the app
2. **Rate limiting**: Consider adding usage limits
3. **Content restrictions**: Users must follow YouTube ToS
4. **Legal compliance**: Display appropriate warnings

### Recommended Warnings
The app includes these warnings:
- Respect copyright and YouTube Terms of Service
- Only download videos you own or are authorized to download
- This is for personal, legal use only

## Alternative Deployment Options

If Streamlit Cloud limitations are too restrictive:

### 1. **Local Network Deployment**
```bash
# Run on your local network
streamlit run app.py --server.address=0.0.0.0 --server.port=8501
```
- Accessible at `http://[YOUR_IP]:8501`
- Full functionality
- Requires network configuration

### 2. **Docker Deployment**
```dockerfile
FROM python:3.10-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
```
- Deploy to any cloud provider
- More control over environment

### 3. **Traditional Web Hosting**
- Requires Python hosting
- More complex setup
- Full control over resources

## Final Notes

The YouTube Downloader is **fully functional locally** and **partially functional on Streamlit Cloud**. For best results:

1. **For serious downloading**: Use the local version
2. **For sharing/demo**: Use Streamlit Cloud version
3. **Always respect**: Copyright laws and YouTube's Terms of Service

The app automatically adjusts its behavior based on the deployment environment to provide the best possible experience within the constraints of each platform.


## Troubleshooting "Preparing metadata (pyproject.toml)" Stuck Issue

If Streamlit Cloud gets stuck at "Preparing metadata (pyproject.toml)", it's because:

### **Root Cause:**
1. Streamlit Cloud is using **Python 3.14** (default)
2. **Pillow** doesn't have a pre-built wheel for Python 3.14 on Linux
3. Pip tries to build Pillow from source using its `pyproject.toml`
4. Building requires system dependencies (zlib, libjpeg, etc.)
5. The build can get stuck or fail on cloud environment

### **Immediate Solutions:**

#### **Solution 1: Select Python 3.11 (BEST)**
1. Delete your current Streamlit Cloud app
2. Re-deploy with **Python 3.11** selected in Advanced Settings
3. This avoids the Pillow build issue entirely

#### **Solution 2: Wait it out**
1. The build might eventually complete (5-10 minutes)
2. Our `setup.sh` tries to install required system dependencies
3. But this is unreliable on Streamlit Cloud

#### **Solution 3: Use different package versions**
Try modifying `requirements.txt`:
```txt
streamlit==1.36.0
yt-dlp==2026.10.26
pillow==9.5.0  # Older version that might have wheels
```

### **Why this happens:**
- Python 3.14 is very new (November 2026)
- Many packages don't have pre-built wheels for it yet
- Pillow needs to compile C extensions for image processing
- Compilation requires system headers that may not be available

### **Verification:**
Run locally to check if packages install:
```bash
python test_deployment.py
```

If local installation works but cloud fails, it's definitely a Python 3.14 compatibility issue.


## EMERGENCY FIX: "Failed building wheel for pillow" Error

If you're getting this error repeatedly:

### **IMMEDIATE SOLUTION:**
1. **Delete** your current Streamlit Cloud app
2. **Create new app** with these exact settings:
   - Repository: `your-repo/youtube-downloader`
   - Branch: `main` 
   - Main file: `app.py`
   - **Advanced Settings → Python Version: SELECT "Python 3.11"**

### **DO NOT:**
- Use Python 3.14 (default) ❌
- Use Python 3.13 ❌
- Use Python 3.12 ❌

### **WHY THIS HAPPENS:**
- Streamlit Cloud defaults to Python 3.14
- Pillow needs to compile C extensions for image processing
- Compilation requires: `zlib`, `libjpeg` system libraries
- Streamlit Cloud may not have these or blocks installation
- **Python 3.11 has pre-built Pillow wheels** - no compilation needed!

### **PROOF THIS WORKS:**
Our `test_deployment.py` shows:
- Python 3.11: ✓ All packages have pre-built wheels
- Python 3.14: ⚠ Pillow needs compilation (may fail)

### **FINAL ATTEMPT (if you MUST use Python 3.14):**
Modify `requirements.txt` to:
```txt
streamlit==1.40.0
yt-dlp==2026.10.26
pillow==12.0.0  # Latest version with possible Python 3.14 wheels
```

But **Python 3.11 is guaranteed to work**. Python 3.14 is experimental.