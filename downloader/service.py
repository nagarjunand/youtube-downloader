"""
Core YouTube downloader service using yt-dlp
Handles individual video downloads with quality and format options
"""

import os
import re
import subprocess
import yt_dlp
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import json
from datetime import datetime

from .utils import sanitize_filename, format_size, ensure_directory


class YouTubeDownloader:
    """Main downloader service for YouTube videos"""
    
    def __init__(self, download_dir: str = "downloads"):
        """
        Initialize the downloader
        
        Args:
            download_dir: Base directory for downloads
        """
        self.download_dir = Path(download_dir)
        ensure_directory(self.download_dir)
        
        # Quality mapping
        self.quality_options = {
            "best": "best[height<=1080]",
            "1080p": "best[height<=1080]",
            "720p": "best[height<=720]",
            "480p": "best[height<=480]",
            "360p": "best[height<=360]"
        }
        
    def get_video_info(self, url: str) -> Optional[Dict]:
        """
        Get video information without downloading
        
        Args:
            url: YouTube video URL
            
        Returns:
            Dictionary with video information or None if error
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'force_generic_extractor': False,
            'js_runtimes': {'none': {}},  # Disable JavaScript requirement
            'ignoreerrors': True,  # Don't fail on format issues
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if info:
                    # Extract relevant info
                    video_info = {
                        'title': info.get('title', 'Unknown Title'),
                        'duration': info.get('duration', 0),
                        'uploader': info.get('uploader', 'Unknown'),
                        'upload_date': info.get('upload_date', ''),
                        'view_count': info.get('view_count', 0),
                        'like_count': info.get('like_count', 0),
                        'description': info.get('description', '')[:200] + '...' if info.get('description') else '',
                        'thumbnail': info.get('thumbnail', ''),
                        'webpage_url': info.get('webpage_url', url),
                        'is_live': info.get('is_live', False),
                        'availability': info.get('availability', 'public'),
                        'formats': self._get_available_formats(info),
                        'best_formats': self._get_best_available_formats(info)
                    }
                    return video_info
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
            
    def _get_available_formats(self, info: Dict) -> List[Dict]:
        """Extract available video formats"""
        formats = []
        if 'formats' in info:
            for fmt in info['formats']:
                # Include formats that have video (vcodec != 'none')
                if fmt.get('vcodec') != 'none':
                    # Safely get height, ensuring it's not None
                    height = fmt.get('height', 0)
                    if height is None:
                        height = 0
                    
                    formats.append({
                        'format_id': fmt.get('format_id'),
                        'ext': fmt.get('ext'),
                        'resolution': fmt.get('resolution', 'unknown'),
                        'height': height,
                        'width': fmt.get('width', 0),
                        'fps': fmt.get('fps'),
                        'vcodec': fmt.get('vcodec'),
                        'acodec': fmt.get('acodec'),
                        'filesize': fmt.get('filesize'),
                        'format_note': fmt.get('format_note', ''),
                        'has_video': fmt.get('vcodec') != 'none',
                        'has_audio': fmt.get('acodec') != 'none'
                    })
        return formats
    
    def _get_best_available_formats(self, info: Dict) -> Dict:
        """Get the best available formats for different quality levels"""
        best_formats = {
            '1080p': None,
            '720p': None,
            '480p': None,
            '360p': None,
            'best_combined': None,
            'best_video_only': None,
            'best_audio_only': None
        }
        
        if 'formats' not in info:
            return best_formats
        
        formats = info['formats']
        
        # Find best formats for each resolution
        for fmt in formats:
            # Safely get height with comprehensive None handling
            height = fmt.get('height')
            if height is None:
                height = 0
            
            vcodec = fmt.get('vcodec', 'none')
            acodec = fmt.get('acodec', 'none')
            format_id = fmt.get('format_id', '')
            
            # Helper function to safely get and compare heights
            def safe_height_comparison(best_format_key, max_height):
                """Safely check if this format is better than current best"""
                try:
                    # First check if height is within limit
                    if height > max_height:
                        return False
                    
                    # Get current best height safely
                    current_best = best_formats[best_format_key]
                    if current_best is None:
                        return True  # No current best, so this one is better
                    
                    current_height = current_best.get('height')
                    if current_height is None:
                        current_height = 0
                    
                    # Compare heights
                    return height > current_height
                except (TypeError, KeyError):
                    # If any comparison fails, default to False
                    return False
            
            # Check for combined formats (video + audio)
            if vcodec != 'none' and acodec != 'none':
                # 1080p
                try:
                    if height <= 1080 and (best_formats['1080p'] is None or safe_height_comparison('1080p', 1080)):
                        best_formats['1080p'] = fmt
                except TypeError:
                    pass  # Skip if comparison fails
                
                # 720p
                try:
                    if height <= 720 and (best_formats['720p'] is None or safe_height_comparison('720p', 720)):
                        best_formats['720p'] = fmt
                except TypeError:
                    pass
                
                # 480p
                try:
                    if height <= 480 and (best_formats['480p'] is None or safe_height_comparison('480p', 480)):
                        best_formats['480p'] = fmt
                except TypeError:
                    pass
                
                # 360p
                try:
                    if height <= 360 and (best_formats['360p'] is None or safe_height_comparison('360p', 360)):
                        best_formats['360p'] = fmt
                except TypeError:
                    pass
                
                # Best combined format overall
                try:
                    if best_formats['best_combined'] is None or safe_height_comparison('best_combined', float('inf')):
                        best_formats['best_combined'] = fmt
                except TypeError:
                    pass
            
            # Best video-only format
            if vcodec != 'none' and acodec == 'none':
                try:
                    if best_formats['best_video_only'] is None or safe_height_comparison('best_video_only', float('inf')):
                        best_formats['best_video_only'] = fmt
                except TypeError:
                    pass
            
            # Best audio-only format
            if vcodec == 'none' and acodec != 'none':
                if best_formats['best_audio_only'] is None:
                    best_formats['best_audio_only'] = fmt
        
        return best_formats
    
    def download_video(
        self,
        url: str,
        quality: str = "best",
        output_format: str = "mp4",
        download_dir: Optional[str] = None,
        progress_hook: Optional[callable] = None
    ) -> Dict:
        """
        Download a YouTube video
        
        Args:
            url: YouTube video URL
            quality: Video quality (best, 1080p, 720p, 480p, 360p)
            output_format: Output format (mp4)
            download_dir: Optional custom download directory
            progress_hook: Callback function for progress updates
            
        Returns:
            Dictionary with download result
        """
        if download_dir:
            output_path = Path(download_dir)
        else:
            output_path = self.download_dir
            
        ensure_directory(output_path)
        
        # Configure yt-dlp options with flexible format selection
        ydl_opts = {
            # Format will be set in the fallback loop
            'format': 'best',  # Default fallback
            'outtmpl': str(output_path / '%(title)s.%(ext)s'),
            'quiet': False,
            'no_warnings': False,
            'progress_hooks': [progress_hook] if progress_hook else [],
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': output_format,
            }],
            'merge_output_format': output_format,
            'verbose': True,
            # Limits for safety and compatibility
            'max_filesize': None,
            'ratelimit': None,
            'throttledratelimit': None,
            # Compatibility options
            'compat_opts': {
                'no-youtube-unavailable-videos': True,
                'youtube-skip-dash-manifest': True,
            },
            # Error handling - allow fallback
            'ignoreerrors': True,  # Changed from False to True to allow fallback
            'nooverwrites': True,
            'continuedl': True,
            # Metadata
            'writethumbnail': False,
            'writeinfojson': False,
            'writesubtitles': False,
            'writeautomaticsub': False,
            'embedsubtitles': False,
            'embedthumbnail': False,
            'embedmetadata': False,
            # Networking
            'socket_timeout': 30,
            'retries': 10,
            'fragment_retries': 10,
            'skip_unavailable_fragments': True,
            'keep_fragments': False,
            # JavaScript runtime configuration - disable to avoid requirement
            'js_runtimes': {'none': {}},  # Disable JavaScript requirement
        }
        
        # Define progressive fallback format selectors based on quality
        quality_fallbacks = {
            "best": [
                "best[height<=1080]",  # Try best up to 1080p
                "best",  # Fallback to absolute best
                "bestvideo[height<=1080]+bestaudio/best[height<=1080]",  # Separate streams
                "bestvideo+bestaudio/best"  # Any separate streams
            ],
            "1080p": [
                "best[height<=1080]",  # Combined up to 1080p
                "best[height<=720]",  # Fallback to 720p limit
                "best[height<=480]",  # Fallback to 480p limit
                "best[height<=360]",  # Fallback to 360p limit
                "best",  # Absolute fallback
                "bestvideo[height<=1080]+bestaudio/best[height<=1080]",  # Separate streams
                "bestvideo+bestaudio/best"  # Any separate streams
            ],
            "720p": [
                "best[height<=720]",  # Combined up to 720p
                "best[height<=480]",  # Fallback to 480p limit
                "best[height<=360]",  # Fallback to 360p limit
                "best",  # Absolute fallback
                "bestvideo[height<=720]+bestaudio/best[height<=720]",  # Separate streams
                "bestvideo+bestaudio/best"  # Any separate streams
            ],
            "480p": [
                "best[height<=480]",  # Combined up to 480p
                "best[height<=360]",  # Fallback to 360p limit
                "best",  # Absolute fallback
                "bestvideo[height<=480]+bestaudio/best[height<=480]",  # Separate streams
                "bestvideo+bestaudio/best"  # Any separate streams
            ],
            "360p": [
                "best[height<=360]",  # Combined up to 360p
                "best",  # Absolute fallback
                "bestvideo[height<=360]+bestaudio/best[height<=360]",  # Separate streams
                "bestvideo+bestaudio/best"  # Any separate streams
            ]
        }
        
        # Get the fallback chain for the requested quality
        fallback_chain = quality_fallbacks.get(quality, quality_fallbacks["best"])
        
        result = {
            'success': False,
            'filepath': None,
            'filename': None,
            'error': None,
            'duration': 0,
            'filesize': 0,
            'actual_quality': None,
            'format_used': None
        }
        
        # Try each format selector in the fallback chain
        for format_selector in fallback_chain:
            try:
                # Update format selector for this attempt
                attempt_opts = ydl_opts.copy()
                attempt_opts['format'] = format_selector
                attempt_opts['ignoreerrors'] = False  # Don't ignore errors for individual attempts
                
                with yt_dlp.YoutubeDL(attempt_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    
                    if info:
                        # Get downloaded file info
                        filename = ydl.prepare_filename(info)
                        filepath = Path(filename)
                        
                        # Determine actual quality from downloaded file
                        actual_quality = quality
                        try:
                            if 'height' in info and info['height'] is not None:
                                height = info['height']
                                if height <= 360:
                                    actual_quality = "360p"
                                elif height <= 480:
                                    actual_quality = "480p"
                                elif height <= 720:
                                    actual_quality = "720p"
                                elif height <= 1080:
                                    actual_quality = "1080p"
                                else:
                                    actual_quality = f"{height}p"
                        except (TypeError, KeyError):
                            # If height comparison fails, keep the requested quality
                            pass
                        
                        # Update result
                        result.update({
                            'success': True,
                            'filepath': str(filepath),
                            'filename': filepath.name,
                            'duration': info.get('duration', 0),
                            'filesize': filepath.stat().st_size if filepath.exists() else 0,
                            'title': info.get('title', 'Unknown'),
                            'thumbnail': info.get('thumbnail', ''),
                            'actual_quality': actual_quality,
                            'format_used': format_selector,
                            'requested_quality': quality
                        })
                        
                        # Success! Break out of the fallback loop
                        break
                        
            except yt_dlp.utils.ExtractorError as e:
                error_msg = str(e)
                # If it's a format error, try the next fallback
                if "Requested format is not available" in error_msg or "format is not available" in error_msg.lower():
                    continue  # Try next format selector
                else:
                    # Other extractor error
                    result['error'] = f"Extraction error: {error_msg}"
                    break  # Stop trying
                    
            except yt_dlp.utils.DownloadError as e:
                error_msg = str(e)
                # If it's a format error, try the next fallback
                if "Requested format is not available" in error_msg or "format is not available" in error_msg.lower():
                    continue  # Try next format selector
                else:
                    # Other download error
                    result['error'] = f"Download error: {error_msg}"
                    break  # Stop trying
                    
            except Exception as e:
                # Unexpected error
                result['error'] = f"Unexpected error: {str(e)}"
                break  # Stop trying
        
        # If we tried all fallbacks and still failed
        if not result['success'] and not result['error']:
            result['error'] = f"Download failed: Could not find a compatible format for {quality} quality. Try a different quality setting."
        
        return result
    
    def check_ffmpeg_available(self) -> bool:
        """Check if FFmpeg is installed and available"""
        try:
            result = subprocess.run(
                ['ffmpeg', '-version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.SubprocessError, FileNotFoundError):
            return False
    
    def validate_video_url(self, url: str) -> Tuple[bool, str]:
        """
        Validate if URL is a valid YouTube URL
        
        Args:
            url: URL to validate
            
        Returns:
            Tuple of (is_valid, message)
        """
        # YouTube URL patterns
        patterns = [
            r'(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+',
            r'(https?://)?(www\.)?youtube\.com/watch\?v=[\w-]+',
            r'(https?://)?(www\.)?youtube\.com/playlist\?list=[\w-]+',
            r'(https?://)?(www\.)?youtu\.be/[\w-]+'
        ]
        
        for pattern in patterns:
            if re.match(pattern, url, re.IGNORECASE):
                return True, "Valid YouTube URL"
        
        return False, "Invalid YouTube URL. Please enter a valid YouTube video or playlist URL."
    
    def get_download_progress(self, d: Dict) -> Dict:
        """
        Parse yt-dlp progress dictionary
        
        Args:
            d: yt-dlp progress dictionary
            
        Returns:
            Formatted progress information
        """
        progress_info = {
            'status': d.get('status', 'unknown'),
            'downloaded_bytes': d.get('downloaded_bytes', 0),
            'total_bytes': d.get('total_bytes', 0),
            'speed': d.get('speed', 0),
            'eta': d.get('eta', 0),
            'elapsed': d.get('elapsed', 0),
            'filename': d.get('filename', ''),
            'tmpfilename': d.get('tmpfilename', '')
        }
        
        # Calculate percentage
        if progress_info['total_bytes'] > 0:
            progress_info['percent'] = (progress_info['downloaded_bytes'] / progress_info['total_bytes']) * 100
        else:
            progress_info['percent'] = 0
            
        # Format human-readable values
        progress_info['downloaded_str'] = format_size(progress_info['downloaded_bytes'])
        progress_info['total_str'] = format_size(progress_info['total_bytes'])
        progress_info['speed_str'] = f"{format_size(progress_info['speed'])}/s"
        
        # Format ETA
        if progress_info['eta']:
            minutes, seconds = divmod(progress_info['eta'], 60)
            hours, minutes = divmod(minutes, 60)
            if hours > 0:
                progress_info['eta_str'] = f"{hours}h {minutes}m {seconds}s"
            elif minutes > 0:
                progress_info['eta_str'] = f"{minutes}m {seconds}s"
            else:
                progress_info['eta_str'] = f"{seconds}s"
        else:
            progress_info['eta_str'] = "Unknown"
            
        return progress_info
    
    def _get_format_selector_for_quality(self, quality: str, video_info: Optional[Dict]) -> str:
        """
        Get appropriate format selector based on quality and available formats
        
        Args:
            quality: Requested quality (best, 1080p, 720p, etc.)
            video_info: Video information from get_video_info()
            
        Returns:
            Format selector string for yt-dlp
        """
        # Default format selectors
        format_selectors = {
            "best": "bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
            "720p": "bestvideo[height<=720]+bestaudio/best[height<=720]",
            "480p": "bestvideo[height<=480]+bestaudio/best[height<=480]",
            "360p": "bestvideo[height<=360]+bestaudio/best[height<=360]"
        }
        
        # If we have video info, check if requested quality is available
        if video_info and 'best_formats' in video_info:
            best_formats = video_info['best_formats']
            
            # Check if the requested quality has a combined format available
            if quality in ["1080p", "720p", "480p", "360p"]:
                if best_formats.get(quality) is None:
                    # Requested quality not available, fall back to best available up to that resolution
                    if quality == "1080p":
                        # Try to find any format up to 1080p
                        for q in ["1080p", "720p", "480p", "360p"]:
                            if best_formats.get(q) is not None:
                                height_limit = 1080 if q == "1080p" else 720 if q == "720p" else 480 if q == "480p" else 360
                                return f"bestvideo[height<={height_limit}]+bestaudio/best[height<={height_limit}]"
                    elif quality == "720p":
                        for q in ["720p", "480p", "360p"]:
                            if best_formats.get(q) is not None:
                                height_limit = 720 if q == "720p" else 480 if q == "480p" else 360
                                return f"bestvideo[height<={height_limit}]+bestaudio/best[height<={height_limit}]"
                    elif quality == "480p":
                        for q in ["480p", "360p"]:
                            if best_formats.get(q) is not None:
                                height_limit = 480 if q == "480p" else 360
                                return f"bestvideo[height<={height_limit}]+bestaudio/best[height<={height_limit}]"
                    elif quality == "360p":
                        if best_formats.get("360p") is not None:
                            return "bestvideo[height<=360]+bestaudio/best[height<=360]"
        
        # Return the default selector for the quality
        return format_selectors.get(quality, format_selectors["best"])