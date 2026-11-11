"""
Utility functions for the YouTube downloader
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import unicodedata


def sanitize_filename(filename: str, max_length: int = 200) -> str:
    """
    Sanitize filename to be filesystem-safe
    
    Args:
        filename: Original filename
        max_length: Maximum filename length
        
    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    filename = unicodedata.normalize('NFKD', filename)
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)  # Remove control characters
    
    # Replace multiple spaces/underscores with single underscore
    filename = re.sub(r'[_ ]+', '_', filename)
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' ._')
    
    # Truncate if too long
    if len(filename) > max_length:
        name, ext = os.path.splitext(filename)
        if len(ext) > 10:  # Unusually long extension
            ext = ext[:10]
        filename = name[:max_length - len(ext)] + ext
    
    # Ensure filename is not empty
    if not filename:
        filename = 'untitled_video'
    
    return filename


def validate_url(url: str) -> Tuple[bool, str]:
    """
    Validate if URL is a valid YouTube URL
    
    Args:
        url: URL to validate
        
    Returns:
        Tuple of (is_valid, message)
    """
    if not url or not url.strip():
        return False, "Please enter a URL"
    
    # Basic URL validation
    url_patterns = [
        r'(https?://)?(www\.)?youtube\.com/watch\?v=[\w-]+(&.*)?',
        r'(https?://)?(www\.)?youtube\.com/playlist\?list=[\w-]+(&.*)?',
        r'(https?://)?(www\.)?youtu\.be/[\w-]+',
        r'(https?://)?(www\.)?youtube\.com/shorts/[\w-]+'
    ]
    
    for pattern in url_patterns:
        if re.match(pattern, url.strip(), re.IGNORECASE):
            return True, "Valid YouTube URL"
    
    return False, "Invalid YouTube URL. Please enter a valid YouTube video or playlist URL."


def format_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    if size_bytes == 0:
        return "0 B"
    
    units = ['B', 'KB', 'MB', 'GB', 'TB']
    unit_index = 0
    
    while size_bytes >= 1024 and unit_index < len(units) - 1:
        size_bytes /= 1024
        unit_index += 1
    
    return f"{size_bytes:.2f} {units[unit_index]}"


def ensure_directory(directory_path: str) -> bool:
    """
    Ensure directory exists, create if it doesn't
    
    Args:
        directory_path: Path to directory
        
    Returns:
        True if directory exists or was created successfully
    """
    try:
        path = Path(directory_path)
        path.mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory {directory_path}: {e}")
        return False


def get_download_history(download_dir: str, limit: int = 50) -> List[Dict]:
    """
    Get download history from download directory
    
    Args:
        download_dir: Download directory path
        limit: Maximum number of entries to return
        
    Returns:
        List of download history entries
    """
    history = []
    download_path = Path(download_dir)
    
    if not download_path.exists():
        return history
    
    # Walk through download directory
    for root, dirs, files in os.walk(download_path):
        for file in files:
            if file.endswith(('.mp4', '.mkv', '.webm', '.avi', '.mov')):
                file_path = Path(root) / file
                try:
                    stat = file_path.stat()
                    history.append({
                        'filename': file,
                        'filepath': str(file_path),
                        'size': stat.st_size,
                        'size_str': format_size(stat.st_size),
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        'directory': root.replace(str(download_path), '').lstrip('/')
                    })
                except (OSError, PermissionError):
                    continue
    
    # Sort by modification time (newest first)
    history.sort(key=lambda x: x['modified'], reverse=True)
    
    return history[:limit]


def save_download_log(entry: Dict, log_file: str = "download_log.json"):
    """
    Save download entry to log file
    
    Args:
        entry: Download entry dictionary
        log_file: Log file path
    """
    try:
        log_path = Path(log_file)
        
        # Load existing log
        if log_path.exists():
            with open(log_path, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
        else:
            log_data = []
        
        # Add timestamp
        entry['timestamp'] = datetime.now().isoformat()
        
        # Add to log
        log_data.append(entry)
        
        # Save log
        with open(log_path, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        print(f"Error saving download log: {e}")


def load_download_log(log_file: str = "download_log.json") -> List[Dict]:
    """
    Load download log from file
    
    Args:
        log_file: Log file path
        
    Returns:
        List of download entries
    """
    try:
        log_path = Path(log_file)
        if log_path.exists():
            with open(log_path, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading download log: {e}")
    
    return []


def parse_duration(seconds: int) -> str:
    """
    Parse duration in seconds to human-readable format
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes}m {seconds}s"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        return f"{hours}h {minutes}m {seconds}s"


def is_playlist_url(url: str) -> bool:
    """
    Check if URL is a playlist URL
    
    Args:
        url: URL to check
        
    Returns:
        True if URL is a playlist URL
    """
    playlist_patterns = [
        r'youtube\.com/playlist\?list=',
        r'youtube\.com/watch\?.*list=',
        r'youtube\.com/.*/playlists'
    ]
    
    for pattern in playlist_patterns:
        if re.search(pattern, url, re.IGNORECASE):
            return True
    
    return False


def get_safe_video_title(info: Dict) -> str:
    """
    Get safe video title from yt-dlp info
    
    Args:
        info: yt-dlp info dictionary
        
    Returns:
        Safe video title
    """
    title = info.get('title', 'Untitled Video')
    return sanitize_filename(title)