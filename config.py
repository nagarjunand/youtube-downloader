"""
Configuration settings for YouTube Downloader
"""

import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Application configuration"""
    
    # Application settings
    APP_NAME = "YouTube Downloader"
    APP_VERSION = "1.0.0"
    
    # Default download directory
    # Use /tmp on cloud for limited disk space
    import os
    if os.environ.get('STREAMLIT_CLOUD'):
        DEFAULT_DOWNLOAD_DIR = "/tmp/youtube_downloads"
    else:
        DEFAULT_DOWNLOAD_DIR = str(Path.home() / "Downloads" / "YouTube")
    
    # Maximum video resolution (pixels)
    MAX_RESOLUTION = 1080
    
    # Supported formats
    SUPPORTED_FORMATS = ['mp4']
    
    # Quality options
    QUALITY_OPTIONS = [
        ("best", "Best available (up to 1080p)"),
        ("1080p", "1080p"),
        ("720p", "720p"),
        ("480p", "480p"),
        ("360p", "360p")
    ]
    
    # Quality mapping for yt-dlp
    QUALITY_MAPPING = {
        "best": "best[height<=1080]",
        "1080p": "best[height<=1080]",
        "720p": "best[height<=720]",
        "480p": "best[height<=480]",
        "360p": "best[height<=360]"
    }
    
    # Download settings
    DEFAULT_QUALITY = "best"
    DEFAULT_FORMAT = "mp4"
    
    # Streamlit settings
    STREAMLIT_THEME = {
        "primaryColor": "#FF0000",  # YouTube red
        "backgroundColor": "#FFFFFF",
        "secondaryBackgroundColor": "#F0F2F6",
        "textColor": "#262730",
        "font": "sans serif"
    }
    
    # UI settings
    MAX_FILENAME_LENGTH = 200
    MAX_URL_LENGTH = 500
    
    # Network settings
    DOWNLOAD_TIMEOUT = 300  # 5 minutes
    MAX_RETRIES = 3
    CHUNK_SIZE = 8192  # 8KB chunks
    
    # Progress update interval (milliseconds)
    PROGRESS_UPDATE_INTERVAL = 500
    
    # Logging settings
    LOG_FILE = "youtube_downloader.log"
    LOG_LEVEL = "INFO"
    
    # Cache settings
    CACHE_TTL = 3600  # 1 hour
    
    @classmethod
    def get_download_dir(cls) -> str:
        """Get download directory, create if it doesn't exist"""
        download_dir = cls.DEFAULT_DOWNLOAD_DIR
        os.makedirs(download_dir, exist_ok=True)
        return download_dir
    
    @classmethod
    def get_config_dict(cls) -> Dict[str, Any]:
        """Get all configuration as dictionary"""
        return {
            key: value for key, value in cls.__dict__.items() 
            if not key.startswith('_') and not callable(value)
        }
    
    @classmethod
    def validate_quality(cls, quality: str) -> str:
        """Validate quality setting"""
        if quality in cls.QUALITY_OPTIONS_DICT:
            return quality
        return cls.DEFAULT_QUALITY
    
    @classmethod
    def validate_format(cls, format_str: str) -> str:
        """Validate format setting"""
        if format_str.lower() in cls.SUPPORTED_FORMATS:
            return format_str.lower()
        return cls.DEFAULT_FORMAT


# Quality options dictionary for easy access
QUALITY_OPTIONS_DICT = {opt[0]: opt[1] for opt in Config.QUALITY_OPTIONS}


def load_user_config() -> Dict[str, Any]:
    """
    Load user configuration from file
    
    Returns:
        User configuration dictionary
    """
    config_file = Path.home() / ".youtube_downloader_config.json"
    
    if config_file.exists():
        try:
            import json
            with open(config_file, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    
    return {}


def save_user_config(config: Dict[str, Any]) -> bool:
    """
    Save user configuration to file
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if successful
    """
    try:
        config_file = Path.home() / ".youtube_downloader_config.json"
        import json
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception:
        return False


def get_user_setting(key: str, default: Any = None) -> Any:
    """
    Get user setting from configuration
    
    Args:
        key: Setting key
        default: Default value if not found
        
    Returns:
        Setting value
    """
    user_config = load_user_config()
    return user_config.get(key, default)


def set_user_setting(key: str, value: Any) -> bool:
    """
    Set user setting in configuration
    
    Args:
        key: Setting key
        value: Setting value
        
    Returns:
        True if successful
    """
    user_config = load_user_config()
    user_config[key] = value
    return save_user_config(user_config)