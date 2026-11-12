# YouTube Video & Playlist Downloader

A lightweight YouTube downloader application that runs entirely on your local machine. Download YouTube videos and playlists with both video and audio combined into single MP4 files.

## Features

- **Local Execution**: Runs entirely on your machine, no cloud services
- **Video & Playlist Support**: Download individual videos or entire playlists
- **Quality Options**: Choose from multiple quality levels (up to 1080p)
- **MP4 Output**: Videos include both video and audio in MP4 format
- **Modern UI**: Clean, user-friendly interface built with Streamlit
- **Real-time Progress**: See download progress, speed, and ETA
- **Error Handling**: Meaningful error messages for common issues
- **Download History**: Track your download history
- **Cross-platform**: Works on macOS and Windows

## Prerequisites

### 1. Python 3.8 or higher
- Download from [python.org](https://www.python.org/downloads/)
- Verify installation: `python --version` or `python3 --version`

### 2. FFmpeg (Required for video processing)
#### macOS:
```bash
# Using Homebrew
brew install ffmpeg

# Or download from official site
# https://ffmpeg.org/download.html
```

#### Windows:
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add to PATH:
   - Open System Properties → Advanced → Environment Variables
   - Edit "Path" variable
   - Add the `bin` folder path (e.g., `C:\ffmpeg\bin`)
   - Restart terminal/command prompt

#### Verify FFmpeg Installation:
```bash
ffmpeg -version
```

### 3. YouTube Access
- Only download videos you own or are authorized to download
- Respect YouTube's Terms of Service and copyright restrictions
- Do not bypass DRM, authentication restrictions, or technical protections

## Installation

### Method 1: Using pip (Recommended)

1. **Clone or download the project**
```bash
git clone https://github.com/yourusername/youtube-downloader.git
cd youtube-downloader
```

2. **Create and activate virtual environment (Recommended)**
```bash
# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

### Method 2: Using pipenv

1. **Install pipenv**
```bash
pip install pipenv
```

2. **Install dependencies**
```bash
pipenv install
pipenv shell
```

## Usage

### Starting the Application

1. **Navigate to project directory**
```bash
cd youtube-downloader
```

2. **Start the Streamlit application**
```bash
streamlit run app.py
```

3. **Open your browser**
- The application will automatically open in your default browser
- If not, open: `http://localhost:8501`

### Using the Application

#### 1. Enter YouTube URL
- Paste a valid YouTube video or playlist URL
- The application will detect if it's a video or playlist

#### 2. Configure Settings
- **Video Quality**: Best available (up to 1080p), 1080p, 720p, 480p, or 360p
- **Output Format**: MP4 (default)
- **Download Directory**: Customize where files are saved
- **Playlist Options**: Create folders, skip existing files

#### 3. Start Download
- Click "Download Video" or "Download Playlist"
- Monitor progress in real-time
- View download history

#### 4. Find Your Files
- Default location: `Downloads/YouTube/` in your home directory
- Playlists are organized in separate folders
- Use "Open Download Folder" button in sidebar

## Project Structure

```
youtube-downloader/
├── app.py                    # Main Streamlit application
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── downloads/              # Default download directory
├── downloader/             # Core downloader modules
│   ├── __init__.py
│   ├── service.py         # Video downloader service
│   ├── playlist.py        # Playlist handler
│   └── utils.py           # Utility functions
└── tests/                  # Test files
```

## Key Components

### 1. YouTubeDownloader (`downloader/service.py`)
- Core video downloading functionality
- Quality selection and format conversion
- Progress tracking and error handling

### 2. PlaylistHandler (`downloader/playlist.py`)
- Playlist information extraction
- Batch video downloading
- Progress tracking for multiple videos

### 3. Utilities (`downloader/utils.py`)
- URL validation
- Filename sanitization
- File operations and history tracking

### 4. Configuration (`config.py`)
- Application settings
- Quality mappings
- Default paths and options

## Features in Detail

### Video Download
- Downloads video and audio as single MP4 file
- Automatically merges separate streams using FFmpeg
- Preserves original video title as filename
- Sanitizes filenames for filesystem compatibility

### Playlist Download
- Detects playlist URLs automatically
- Shows playlist title and video count
- Downloads videos sequentially
- Organizes files in playlist-named folders
- Skips already downloaded videos

### Progress Tracking
- Real-time download percentage
- Download speed and ETA
- File size information
- Status updates (waiting, downloading, processing, completed, failed)

### Error Handling
- Invalid YouTube URLs
- Private or unavailable videos
- Network interruptions
- Insufficient disk space
- FFmpeg not installed

## Troubleshooting

### Common Issues

#### 1. "FFmpeg not found" error
- Verify FFmpeg installation: `ffmpeg -version`
- Ensure FFmpeg is in your system PATH
- Restart the application after installing FFmpeg

#### 2. "Invalid YouTube URL" error
- Ensure URL starts with `https://www.youtube.com/` or `https://youtu.be/`
- Check for typos in the URL
- Try copying the URL directly from YouTube

#### 3. Download fails or stalls
- Check your internet connection
- Ensure sufficient disk space
- Try a different video quality
- Restart the application

#### 4. "Private video" or "Age-restricted" error
- These videos cannot be downloaded without authentication
- Only public, available videos can be downloaded

#### 5. Slow download speed
- Check your internet connection speed
- Try during off-peak hours
- Close other bandwidth-intensive applications

### Debug Mode

To see detailed logs, run:
```bash
streamlit run app.py --logger.level=debug
```

## Development

### Running Tests
```bash
# Navigate to project directory
cd youtube-downloader

# Run tests
pytest tests/
```

### Adding Features

1. **Modify downloader modules** for core functionality changes
2. **Update app.py** for UI changes
3. **Edit config.py** for configuration changes
4. **Add tests** in `tests/` directory

### Code Style
- Follow PEP 8 guidelines
- Use type hints for function signatures
- Add docstrings for public functions
- Keep functions focused and modular

## Legal and Ethical Considerations

### Important
- **Only download videos you own or are authorized to download**
- **Respect copyright laws and YouTube's Terms of Service**
- **Do not use this tool for unauthorized downloading**
- **This tool is for personal, legal use only**

### YouTube Terms of Service
- YouTube's Terms prohibit downloading videos without permission
- Some videos have technical protections that should not be bypassed
- Respect content creators' rights and choices

### Fair Use
In some jurisdictions, limited downloading may fall under "fair use" for:
- Personal archival of content you own
- Educational purposes
- Commentary and criticism

Consult local laws and YouTube's Terms for guidance.

## Support

### Issues and Questions
1. Check the [Troubleshooting](#troubleshooting) section
2. Review error messages in the application
3. Ensure all prerequisites are installed

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Deployment

### Deploy to Streamlit Cloud

1. **Push to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/youtube-downloader-app.git
   git push -u origin main
   ```

2. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file to `app.py`
   - Click "Deploy"

3. **Access Your App**:
   - Your app will be available at: `https://youtube-downloader-app.streamlit.app`
   - Cloud limitations: 1GB storage, limited FFmpeg capabilities

### Local Development
```bash
# Clone and setup
git clone https://github.com/YOUR_USERNAME/youtube-downloader-app.git
cd youtube-downloader-app
pip install -r requirements.txt
streamlit run app.py
```

## License

This project is for educational purposes. Users are responsible for ensuring their use complies with applicable laws and YouTube's Terms of Service.

## Acknowledgments

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) for YouTube downloading capabilities
- [FFmpeg](https://ffmpeg.org/) for video processing
- [Streamlit](https://streamlit.io/) for the web interface

---

**Disclaimer**: This tool is provided for educational purposes. The developers are not responsible for how users choose to use this tool. Always respect copyright laws and content creators' rights.

**Cloud Deployment Note**: The free tier of Streamlit Cloud has limited storage and FFmpeg capabilities. For full functionality, run locally or upgrade to a paid plan.