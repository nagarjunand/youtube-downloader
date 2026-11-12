"""
YouTube Downloader - Streamlit Application
Main UI for downloading YouTube videos and playlists
"""

import streamlit as st
import os
import sys
from pathlib import Path
import time
from datetime import datetime
import json

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from downloader import YouTubeDownloader, PlaylistHandler
from downloader.utils import validate_url, format_size, get_download_history, is_playlist_url
import config
import sys
import os


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'downloader' not in st.session_state:
        st.session_state.downloader = YouTubeDownloader(config.Config.get_download_dir())
    
    if 'playlist_handler' not in st.session_state:
        st.session_state.playlist_handler = PlaylistHandler(config.Config.get_download_dir())
    
    if 'download_history' not in st.session_state:
        st.session_state.download_history = []
    
    if 'current_progress' not in st.session_state:
        st.session_state.current_progress = {}
    
    if 'download_active' not in st.session_state:
        st.session_state.download_active = False
    
    if 'download_results' not in st.session_state:
        st.session_state.download_results = {}
    
    if 'video_info' not in st.session_state:
        st.session_state.video_info = None
    
    if 'playlist_info' not in st.session_state:
        st.session_state.playlist_info = None


def setup_page():
    """Configure Streamlit page settings"""
    st.set_page_config(
        page_title=config.Config.APP_NAME,
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #FF0000;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 15px;
        margin: 10px 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 15px;
        margin: 10px 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 15px;
        margin: 10px 0;
    }
    .progress-bar {
        height: 20px;
        background-color: #f0f0f0;
        border-radius: 10px;
        overflow: hidden;
        margin: 10px 0;
    }
    .progress-fill {
        height: 100%;
        background-color: #FF0000;
        transition: width 0.3s ease;
    }
    .video-card {
        border: 1px solid #ddd;
        border-radius: 5px;
        padding: 10px;
        margin: 5px 0;
        background-color: #f9f9f9;
    }
    </style>
    """, unsafe_allow_html=True)


def display_header(is_streamlit_cloud=False):
    """Display application header"""
    st.markdown(f'<h1 class="main-header">{config.Config.APP_NAME}</h1>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-header">Download YouTube videos and playlists locally in MP4 format</div>', unsafe_allow_html=True)
    
    # Status indicators
    col1, col2, col3 = st.columns(3)
    
    with col1:
        ffmpeg_available = st.session_state.downloader.check_ffmpeg_available()
        if ffmpeg_available:
            if is_streamlit_cloud:
                st.warning("⚠ FFmpeg detected but may have limited capabilities on cloud")
                st.caption("Using combined formats for reliability")
            else:
                st.success("✓ FFmpeg available")
        else:
            if is_streamlit_cloud:
                st.warning("⚠ FFmpeg may not be fully available on cloud")
                st.caption("Using combined formats for reliability")
            else:
                st.warning("⚠ FFmpeg not found")
                st.caption("Will use combined formats only")
    
    with col2:
        download_dir = config.Config.get_download_dir()
        st.info(f"📁 Downloads: {download_dir}")
    
    with col3:
        if st.session_state.download_active:
            st.warning("⏳ Download in progress")
        else:
            st.success("✅ Ready")


def url_input_section():
    """Display URL input section"""
    st.header("🔗 Enter YouTube URL")
    
    url = st.text_input(
        "Paste YouTube video or playlist URL:",
        placeholder="https://www.youtube.com/watch?v=... or https://www.youtube.com/playlist?list=...",
        help="Enter a valid YouTube video or playlist URL"
    )
    
    if url:
        is_valid, message = validate_url(url)
        if is_valid:
            st.success(message)
            
            # Check if it's a playlist
            if is_playlist_url(url):
                st.info("🎵 Playlist URL detected")
                return url, 'playlist'
            else:
                st.info("🎬 Video URL detected")
                return url, 'video'
        else:
            st.error(message)
            return None, None
    
    return None, None


def download_options_section():
    """Display download options section"""
    st.header("⚙️ Download Settings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        quality = st.selectbox(
            "Video Quality:",
            options=[opt[0] for opt in config.Config.QUALITY_OPTIONS],
            format_func=lambda x: dict(config.Config.QUALITY_OPTIONS)[x],
            index=0
        )
    
    with col2:
        output_format = st.selectbox(
            "Output Format:",
            options=config.Config.SUPPORTED_FORMATS,
            index=0
        )
    
    with col3:
        download_dir = st.text_input(
            "Download Directory:",
            value=config.Config.get_download_dir(),
            help="Directory where videos will be saved"
        )
    
    # Additional options
    st.subheader("Additional Options")
    col1, col2 = st.columns(2)
    
    with col1:
        create_playlist_folder = st.checkbox(
            "Create playlist folders",
            value=True,
            help="Organize playlist downloads in separate folders"
        )
    
    with col2:
        skip_existing = st.checkbox(
            "Skip existing files",
            value=True,
            help="Skip videos that have already been downloaded"
        )
    
    return {
        'quality': quality,
        'format': output_format,
        'download_dir': download_dir,
        'create_playlist_folder': create_playlist_folder,
        'skip_existing': skip_existing
    }


def get_video_info(url: str):
    """Get and display video information"""
    with st.spinner("Fetching video information..."):
        info = st.session_state.downloader.get_video_info(url)
        
        if info:
            st.session_state.video_info = info
            
            st.subheader("📹 Video Information")
            col1, col2 = st.columns(2)
            
            with col1:
                st.image(info.get('thumbnail', ''), width=300)
            
            with col2:
                st.markdown(f"**Title:** {info['title']}")
                if info['duration']:
                    from downloader.utils import parse_duration
                    st.markdown(f"**Duration:** {parse_duration(info['duration'])}")
                st.markdown(f"**Uploader:** {info['uploader']}")
                if info['upload_date']:
                    st.markdown(f"**Uploaded:** {info['upload_date']}")
                if info['view_count']:
                    st.markdown(f"**Views:** {info['view_count']:,}")
            
            if info.get('description'):
                with st.expander("Description"):
                    st.write(info['description'])
            
            return True
        else:
            st.error("Could not retrieve video information. Please check the URL.")
            return False


def get_playlist_info(url: str):
    """Get and display playlist information"""
    with st.spinner("Fetching playlist information..."):
        info = st.session_state.playlist_handler.get_playlist_info(url)
        
        if info:
            st.session_state.playlist_info = info
            
            st.subheader("🎵 Playlist Information")
            st.markdown(f"**Title:** {info['title']}")
            st.markdown(f"**Uploader:** {info['uploader']}")
            st.markdown(f"**Videos:** {info['playlist_count']}")
            
            if info.get('description'):
                with st.expander("Description"):
                    st.write(info['description'])
            
            # Show video list
            st.subheader("📋 Playlist Videos")
            if info['videos']:
                for idx, video in enumerate(info['videos'][:10], 1):  # Show first 10
                    with st.container():
                        col1, col2 = st.columns([1, 4])
                        with col1:
                            st.markdown(f"**{idx}.**")
                        with col2:
                            st.markdown(f"**{video['title']}**")
                            if video['duration']:
                                from downloader.utils import parse_duration
                                st.caption(f"Duration: {parse_duration(video['duration'])}")
                
                if len(info['videos']) > 10:
                    st.info(f"... and {len(info['videos']) - 10} more videos")
            
            return True
        else:
            st.error("Could not retrieve playlist information. Please check the URL.")
            return False


def download_progress_hook(d):
    """Progress hook for yt-dlp"""
    if d['status'] == 'downloading':
        progress_info = st.session_state.downloader.get_download_progress(d)
        st.session_state.current_progress = progress_info
        
        # Update progress in UI
        progress_placeholder = st.session_state.get('progress_placeholder')
        if progress_placeholder:
            with progress_placeholder.container():
                display_progress(progress_info)


def display_progress(progress_info: dict):
    """Display download progress"""
    st.subheader("📊 Download Progress")
    
    if progress_info.get('percent', 0) > 0:
        st.progress(progress_info['percent'] / 100)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Downloaded", progress_info.get('downloaded_str', '0 B'))
        st.metric("Total", progress_info.get('total_str', '0 B'))
    
    with col2:
        st.metric("Speed", progress_info.get('speed_str', '0 B/s'))
        st.metric("ETA", progress_info.get('eta_str', 'Unknown'))
    
    with col3:
        st.metric("Progress", f"{progress_info.get('percent', 0):.1f}%")
        st.metric("Status", progress_info.get('status', 'unknown').title())


def download_video(url: str, options: dict, is_streamlit_cloud: bool = False):
    """Download a single video"""
    st.session_state.download_active = True
    
    try:
        # Create progress placeholder
        progress_placeholder = st.empty()
        st.session_state.progress_placeholder = progress_placeholder
        
        # Start download
        result = st.session_state.downloader.download_video(
            url=url,
            quality=options['quality'],
            output_format=options['format'],
            download_dir=options['download_dir'],
            progress_hook=download_progress_hook,
            is_streamlit_cloud=is_streamlit_cloud  # Pass cloud environment info
        )
        
        # Clear progress placeholder
        progress_placeholder.empty()
        
        # Display result
        if result['success']:
            st.session_state.download_results = result
            
            # Show quality information (actual vs requested)
            requested_quality = result.get('requested_quality', options['quality'])
            actual_quality = result.get('actual_quality', requested_quality)
            
            if actual_quality != requested_quality:
                st.success(f"✅ Download completed! (Requested: {requested_quality}, Actual: {actual_quality})")
                st.info(f"Note: {requested_quality} wasn't available, so {actual_quality} was downloaded instead.")
            else:
                st.success(f"✅ Download completed successfully! ({actual_quality})")
            
            st.markdown(f"**File:** {result['filename']}")
            st.markdown(f"**Size:** {format_size(result['filesize'])}")
            st.markdown(f"**Saved to:** {result['filepath']}")
            
            # Add to history
            st.session_state.download_history.append({
                'type': 'video',
                'title': result.get('title', 'Unknown'),
                'filename': result['filename'],
                'filepath': result['filepath'],
                'size': result['filesize'],
                'requested_quality': requested_quality,
                'actual_quality': actual_quality,
                'timestamp': datetime.now().isoformat(),
                'success': True
            })
            
        else:
            st.error(f"❌ Download failed: {result.get('error', 'Unknown error')}")
            
            st.session_state.download_history.append({
                'type': 'video',
                'title': 'Failed download',
                'error': result.get('error', 'Unknown error'),
                'timestamp': datetime.now().isoformat(),
                'success': False
            })
    
    except Exception as e:
        st.error(f"❌ Error during download: {str(e)}")
    
    finally:
        st.session_state.download_active = False
        st.session_state.current_progress = {}


def download_playlist(url: str, options: dict, is_streamlit_cloud: bool = False):
    """Download a playlist"""
    st.session_state.download_active = True
    
    try:
        # Get playlist info if not already loaded
        if not st.session_state.playlist_info:
            get_playlist_info(url)
        
        # Create progress placeholder
        progress_placeholder = st.empty()
        
        # Define progress callback
        def playlist_progress_callback(progress):
            with progress_placeholder.container():
                st.subheader("📊 Playlist Download Progress")
                
                current = progress.get('current_video', 1)
                total = progress.get('total_videos', 1)
                percent = (current / total) * 100 if total > 0 else 0
                
                st.progress(percent / 100)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Current Video", f"{current} of {total}")
                    st.metric("Progress", f"{percent:.1f}%")
                
                with col2:
                    st.metric("Video Title", progress.get('video_title', 'Unknown'))
                    st.metric("Status", progress.get('status', 'unknown').title())
        
        # Start download
        result = st.session_state.playlist_handler.download_playlist(
            url=url,
            quality=options['quality'],
            output_format=options['format'],
            download_dir=options['download_dir'] if options['create_playlist_folder'] else None,
            skip_existing=options['skip_existing'],
            progress_callback=playlist_progress_callback,
            is_streamlit_cloud=is_streamlit_cloud  # Pass cloud environment info
        )
        
        # Clear progress placeholder
        progress_placeholder.empty()
        
        # Display result
        if result['success']:
            st.success(f"✅ Playlist download completed!")
            
            summary = result.get('summary', {})
            st.markdown(f"**Playlist:** {result['playlist_title']}")
            st.markdown(f"**Downloaded:** {summary.get('total_downloaded', 0)} videos")
            st.markdown(f"**Failed:** {summary.get('total_failed', 0)} videos")
            st.markdown(f"**Skipped:** {summary.get('total_skipped', 0)} videos")
            st.markdown(f"**Total Size:** {summary.get('total_size', '0 B')}")
            st.markdown(f"**Success Rate:** {summary.get('success_rate', '0%')}")
            st.markdown(f"**Saved to:** {result['playlist_dir']}")
            
            # Add to history
            st.session_state.download_history.append({
                'type': 'playlist',
                'title': result['playlist_title'],
                'total_videos': result['total_videos'],
                'downloaded': result['downloaded'],
                'failed': result['failed'],
                'skipped': result['skipped'],
                'playlist_dir': result['playlist_dir'],
                'timestamp': datetime.now().isoformat(),
                'success': True
            })
            
            # Show failed videos if any
            if result['failed']:
                with st.expander("Failed Downloads"):
                    for failed in result['failed']:
                        st.error(f"{failed['title']}: {failed.get('error', 'Unknown error')}")
        
        else:
            st.error(f"❌ Playlist download failed: {result.get('error', 'Unknown error')}")
            
            st.session_state.download_history.append({
                'type': 'playlist',
                'title': result.get('playlist_title', 'Unknown Playlist'),
                'error': result.get('error', 'Unknown error'),
                'timestamp': datetime.now().isoformat(),
                'success': False
            })
    
    except Exception as e:
        st.error(f"❌ Error during playlist download: {str(e)}")
    
    finally:
        st.session_state.download_active = False


def download_history_section():
    """Display download history section"""
    st.header("📜 Download History")
    
    if not st.session_state.download_history:
        st.info("No downloads yet. Start by entering a URL above.")
        return
    
    # Show recent downloads
    for entry in reversed(st.session_state.download_history[-10:]):  # Last 10 entries
        with st.container():
            if entry['success']:
                if entry['type'] == 'video':
                    st.markdown(f"""
                    <div class="success-box">
                    <strong>🎬 Video:</strong> {entry.get('title', 'Unknown')}<br>
                    <strong>📁 File:</strong> {entry.get('filename', 'Unknown')}<br>
                    <strong>📏 Size:</strong> {format_size(entry.get('size', 0))}<br>
                    <strong>🕒 Time:</strong> {entry.get('timestamp', '')}
                    </div>
                    """, unsafe_allow_html=True)
                else:  # playlist
                    st.markdown(f"""
                    <div class="success-box">
                    <strong>🎵 Playlist:</strong> {entry.get('title', 'Unknown')}<br>
                    <strong>📊 Videos:</strong> {len(entry.get('downloaded', []))} downloaded, 
                    {len(entry.get('failed', []))} failed, 
                    {len(entry.get('skipped', []))} skipped<br>
                    <strong>📁 Location:</strong> {entry.get('playlist_dir', 'Unknown')}<br>
                    <strong>🕒 Time:</strong> {entry.get('timestamp', '')}
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="error-box">
                <strong>❌ Failed {entry.get('type', 'download').title()}:</strong> {entry.get('title', 'Unknown')}<br>
                <strong>⚠️ Error:</strong> {entry.get('error', 'Unknown error')}<br>
                <strong>🕒 Time:</strong> {entry.get('timestamp', '')}
                </div>
                """, unsafe_allow_html=True)
    
    # Clear history button
    if st.button("Clear History"):
        st.session_state.download_history = []
        st.rerun()


def sidebar_section(is_streamlit_cloud: bool = False):
    """Display sidebar section"""
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown(f"""
        **{config.Config.APP_NAME} v{config.Config.APP_VERSION}**
        
        A lightweight YouTube downloader that runs entirely on your local machine.
        
        **Features:**
        - Download individual videos
        - Download entire playlists
        - MP4 output with audio
        - Quality selection (up to 1080p)
        - Real-time progress
        - Error handling
        
        **Requirements:**
        - Python 3.8+
        - FFmpeg installed
        - Internet connection
        
        **Note:** Only download videos you own or are authorized to download.
        Respect copyright and YouTube's Terms of Service.
        """)
        
        st.divider()
        
        st.header("📊 Statistics")
        if st.session_state.download_history:
            total_downloads = len(st.session_state.download_history)
            successful = sum(1 for d in st.session_state.download_history if d['success'])
            failed = total_downloads - successful
            
            st.metric("Total Downloads", total_downloads)
            st.metric("Successful", successful)
            st.metric("Failed", failed)
        
        st.divider()
        
        st.header("⚙️ Actions")
        
        if st.button("🔄 Refresh Page"):
            st.rerun()
        
        if st.button("📁 Open Download Folder"):
            download_dir = config.Config.get_download_dir()
            try:
                if sys.platform == "darwin":  # macOS
                    os.system(f'open "{download_dir}"')
                elif sys.platform == "win32":  # Windows
                    os.system(f'explorer "{download_dir}"')
                else:  # Linux
                    os.system(f'xdg-open "{download_dir}"')
                st.success(f"Opened {download_dir}")
            except:
                st.error("Could not open download folder")
        
        if st.button("🛠️ Check FFmpeg"):
            ffmpeg_available = st.session_state.downloader.check_ffmpeg_available()
            if ffmpeg_available:
                if is_streamlit_cloud:
                    st.warning("FFmpeg detected but may have limited capabilities on cloud")
                    st.caption("The app will use combined formats for reliability")
                else:
                    st.success("FFmpeg is available")
            else:
                if is_streamlit_cloud:
                    st.warning("FFmpeg may not be fully available on cloud")
                    st.caption("The app will use combined formats automatically")
                else:
                    st.warning("FFmpeg not found")
                    st.caption("The app will work using combined formats only")
        
        st.divider()
        
        st.header("📝 Quick Guide")
        st.markdown("""
        1. Paste YouTube URL
        2. Adjust settings if needed
        3. Click Download
        4. Wait for completion
        5. Find files in download folder
        """)


def main():
    """Main application function"""
    # Check for deployment environment
    is_streamlit_cloud = os.environ.get('STREAMLIT_CLOUD') is not None
    
    if is_streamlit_cloud:
        st.info("🌐 **Running on Streamlit Cloud** - Some features may be limited")
        # Streamlit Cloud has limited disk space and FFmpeg may not be available
        # We'll adjust behavior accordingly
    
    # Initialize
    initialize_session_state()
    setup_page()
    
    # Display sections
    display_header(is_streamlit_cloud)
    
    # Sidebar
    sidebar_section(is_streamlit_cloud)
    
    # Main content
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # URL input
        url, url_type = url_input_section()
        
        if url:
            # Get video/playlist info
            if url_type == 'video':
                if get_video_info(url):
                    # Download options
                    options = download_options_section()
                    
                    # Download button
                    if st.button("⬇️ Download Video", type="primary", use_container_width=True):
                        download_video(url, options, is_streamlit_cloud)
            
            elif url_type == 'playlist':
                if get_playlist_info(url):
                    # Download options
                    options = download_options_section()
                    
                    # Additional playlist options
                    with st.expander("Playlist Options"):
                        max_videos = st.number_input(
                            "Maximum videos to download:",
                            min_value=1,
                            max_value=100,
                            value=st.session_state.playlist_info['playlist_count'] if st.session_state.playlist_info else 10,
                            help="Limit the number of videos to download"
                        )
                        options['max_videos'] = max_videos
                    
                    # Download button
                    if st.button("⬇️ Download Playlist", type="primary", use_container_width=True):
                        download_playlist(url, options, is_streamlit_cloud)
        
        # Display current progress if active
        if st.session_state.download_active and st.session_state.current_progress:
            display_progress(st.session_state.current_progress)
    
    with col2:
        # Quick actions
        st.header("🚀 Quick Actions")
        
        if st.button("🧹 Clear Input", use_container_width=True):
            st.session_state.video_info = None
            st.session_state.playlist_info = None
            st.rerun()
        
        if st.button("📋 View History", use_container_width=True):
            st.session_state.show_history = True
        
        if st.button("❓ Help", use_container_width=True):
            st.info("""
            **Need Help?**
            
            - Ensure FFmpeg is installed
            - Use valid YouTube URLs
            - Check your internet connection
            - Verify disk space is available
            
            **Common Issues:**
            - Private/unavailable videos cannot be downloaded
            - Age-restricted content requires login
            - Network issues may interrupt downloads
            """)
    
    # Download history section (always visible at bottom)
    st.divider()
    download_history_section()


if __name__ == "__main__":
    # call mains
    main()