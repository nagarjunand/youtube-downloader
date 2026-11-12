"""
Playlist handler for downloading YouTube playlists
"""

import os
import yt_dlp
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import json
from datetime import datetime
import time

from .utils import sanitize_filename, ensure_directory, format_size, validate_url
from .service import YouTubeDownloader


class PlaylistHandler:
    """Handle YouTube playlist downloads"""
    
    def __init__(self, download_dir: str = "downloads"):
        """
        Initialize playlist handler
        
        Args:
            download_dir: Base directory for downloads
        """
        self.download_dir = Path(download_dir)
        ensure_directory(self.download_dir)
        self.downloader = YouTubeDownloader(download_dir)
        
    def get_playlist_info(self, url: str) -> Optional[Dict]:
        """
        Get playlist information without downloading
        
        Args:
            url: YouTube playlist URL
            
        Returns:
            Dictionary with playlist information or None if error
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
            'force_generic_extractor': False,
            'ignoreerrors': True,
            'js_runtimes': {'none': {}},  # Disable JavaScript requirement
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if info and info.get('_type') == 'playlist':
                    playlist_info = {
                        'title': info.get('title', 'Unknown Playlist'),
                        'uploader': info.get('uploader', 'Unknown'),
                        'playlist_count': info.get('playlist_count', 0),
                        'playlist_id': info.get('id', ''),
                        'webpage_url': info.get('webpage_url', url),
                        'description': info.get('description', '')[:200] + '...' if info.get('description') else '',
                        'videos': []
                    }
                    
                    # Extract video information
                    entries = info.get('entries', [])
                    for entry in entries:
                        if entry:
                            video_id = entry.get('id', '')
                            webpage_url = entry.get('webpage_url', '')
                            
                            # If webpage_url is empty but we have a video ID, construct the URL
                            if not webpage_url and video_id:
                                webpage_url = f'https://www.youtube.com/watch?v={video_id}'
                            
                            # Skip if we still don't have a valid URL
                            if not webpage_url:
                                continue
                            
                            video_info = {
                                'id': video_id,
                                'title': entry.get('title', 'Unknown Title'),
                                'duration': entry.get('duration', 0),
                                'uploader': entry.get('uploader', 'Unknown'),
                                'webpage_url': webpage_url,
                                'thumbnail': entry.get('thumbnail', ''),
                                'available': entry.get('availability') != 'unavailable' if entry.get('availability') else True
                            }
                            playlist_info['videos'].append(video_info)
                    
                    return playlist_info
                    
        except Exception as e:
            print(f"Error getting playlist info: {e}")
            return None
    
    def download_playlist(
        self,
        url: str,
        quality: str = "best",
        output_format: str = "mp4",
        download_dir: Optional[str] = None,
        max_videos: Optional[int] = None,
        skip_existing: bool = True,
        progress_callback: Optional[callable] = None,
        is_streamlit_cloud: bool = False  # Add parameter to detect cloud environment
    ) -> Dict:
        """
        Download an entire YouTube playlist
        
        Args:
            url: YouTube playlist URL
            quality: Video quality (best, 1080p, 720p, 480p, 360p)
            output_format: Output format (mp4)
            download_dir: Optional custom download directory
            max_videos: Maximum number of videos to download
            skip_existing: Skip videos that already exist
            progress_callback: Callback function for progress updates
            
        Returns:
            Dictionary with download results
        """
        # Get playlist info first
        playlist_info = self.get_playlist_info(url)
        if not playlist_info:
            return {
                'success': False,
                'error': 'Could not retrieve playlist information',
                'downloaded': [],
                'failed': [],
                'skipped': []
            }
        
        # Create playlist directory
        if download_dir:
            playlist_dir = Path(download_dir) / sanitize_filename(playlist_info['title'])
        else:
            playlist_dir = self.download_dir / sanitize_filename(playlist_info['title'])
        
        ensure_directory(playlist_dir)
        
        # Prepare results
        results = {
            'playlist_title': playlist_info['title'],
            'playlist_dir': str(playlist_dir),
            'total_videos': len(playlist_info['videos']),
            'downloaded': [],
            'failed': [],
            'skipped': [],
            'success': False
        }
        
        # Download each video
        videos = playlist_info['videos']
        if max_videos:
            videos = videos[:max_videos]
        
        for idx, video in enumerate(videos, 1):
            if not video['available']:
                results['skipped'].append({
                    'title': video['title'],
                    'reason': 'Video unavailable'
                })
                continue
            
            # Check if URL is valid
            video_url = video.get('webpage_url', '')
            video_id = video.get('id', '')
            
            # Try to construct URL if missing but we have ID
            if (not video_url or len(video_url.strip()) < 10) and video_id:
                video_url = f'https://www.youtube.com/watch?v={video_id}'
            
            # Final validation using our validate_url function
            if video_url:
                is_valid, _ = validate_url(video_url)
                if not is_valid:
                    video_url = None
            
            if not video_url:
                results['skipped'].append({
                    'title': video['title'],
                    'reason': 'Invalid or missing URL'
                })
                continue
            
            # Check if file already exists
            video_filename = sanitize_filename(video['title']) + f'.{output_format}'
            video_path = playlist_dir / video_filename
            
            if skip_existing and video_path.exists():
                results['skipped'].append({
                    'title': video['title'],
                    'filename': video_filename,
                    'reason': 'File already exists'
                })
                continue
            
            # Call progress callback
            if progress_callback:
                progress_callback({
                    'current_video': idx,
                    'total_videos': len(videos),
                    'video_title': video['title'],
                    'status': 'starting'
                })
            
            try:
                # Double-check URL before downloading
                is_valid, error_msg = validate_url(video_url)
                if not is_valid:
                    results['skipped'].append({
                        'title': video['title'],
                        'reason': f'Invalid URL: {error_msg}'
                    })
                    continue
                
                # Download the video
                download_result = self.downloader.download_video(
                    url=video_url,
                    quality=quality,
                    output_format=output_format,
                    download_dir=str(playlist_dir),
                    is_streamlit_cloud=is_streamlit_cloud  # Pass cloud environment info
                )
                
                if download_result['success']:
                    results['downloaded'].append({
                        'title': video['title'],
                        'filename': download_result['filename'],
                        'filepath': download_result['filepath'],
                        'duration': download_result['duration'],
                        'filesize': download_result['filesize']
                    })
                else:
                    results['failed'].append({
                        'title': video['title'],
                        'error': download_result['error']
                    })
                    
            except yt_dlp.utils.DownloadError as e:
                error_msg = str(e)
                if "is not a valid URL" in error_msg:
                    results['skipped'].append({
                        'title': video['title'],
                        'reason': 'Invalid URL format'
                    })
                else:
                    results['failed'].append({
                        'title': video['title'],
                        'error': error_msg
                    })
            except yt_dlp.utils.ExtractorError as e:
                error_msg = str(e)
                if "is not a valid URL" in error_msg:
                    results['skipped'].append({
                        'title': video['title'],
                        'reason': 'Invalid URL format'
                    })
                else:
                    results['failed'].append({
                        'title': video['title'],
                        'error': error_msg
                    })
            except Exception as e:
                results['failed'].append({
                    'title': video['title'],
                    'error': str(e)
                })
            
            # Small delay between downloads
            time.sleep(1)
        
        # Update overall success
        results['success'] = len(results['downloaded']) > 0
        results['summary'] = self._create_summary(results)
        
        return results
    
    def _create_summary(self, results: Dict) -> Dict:
        """Create a summary of the playlist download"""
        total_size = sum(item.get('filesize', 0) for item in results['downloaded'])
        
        return {
            'total_downloaded': len(results['downloaded']),
            'total_failed': len(results['failed']),
            'total_skipped': len(results['skipped']),
            'total_size': format_size(total_size),
            'success_rate': f"{(len(results['downloaded']) / results['total_videos']) * 100:.1f}%" if results['total_videos'] > 0 else "0%"
        }
    
    def get_playlist_progress(self, current: int, total: int, video_title: str, status: str) -> Dict:
        """
        Generate progress information for playlist download
        
        Args:
            current: Current video number
            total: Total videos in playlist
            video_title: Current video title
            status: Current status (starting, downloading, completed, failed)
            
        Returns:
            Progress information dictionary
        """
        return {
            'current': current,
            'total': total,
            'progress_percent': (current / total) * 100 if total > 0 else 0,
            'video_title': video_title,
            'status': status,
            'timestamp': datetime.now().isoformat()
        }
    
    def check_existing_downloads(self, playlist_title: str, download_dir: Optional[str] = None) -> List[Dict]:
        """
        Check for existing downloads in playlist directory
        
        Args:
            playlist_title: Playlist title
            download_dir: Optional custom download directory
            
        Returns:
            List of existing files
        """
        if download_dir:
            playlist_dir = Path(download_dir) / sanitize_filename(playlist_title)
        else:
            playlist_dir = self.download_dir / sanitize_filename(playlist_title)
        
        existing_files = []
        
        if playlist_dir.exists():
            for file in playlist_dir.glob('*.*'):
                if file.is_file():
                    existing_files.append({
                        'filename': file.name,
                        'filepath': str(file),
                        'size': file.stat().st_size,
                        'modified': datetime.fromtimestamp(file.stat().st_mtime).isoformat()
                    })
        
        return existing_files