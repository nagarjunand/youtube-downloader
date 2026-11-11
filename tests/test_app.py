"""
Test main application components
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from downloader.service import YouTubeDownloader
from downloader.playlist import PlaylistHandler
from config import Config


class TestConfig:
    """Test configuration settings"""
    
    def test_config_values(self):
        """Test configuration values"""
        assert Config.APP_NAME == "YouTube Downloader"
        assert Config.MAX_RESOLUTION == 1080
        assert "mp4" in Config.SUPPORTED_FORMATS
        assert "best" in [opt[0] for opt in Config.QUALITY_OPTIONS]
    
    def test_quality_mapping(self):
        """Test quality mapping"""
        assert "best" in Config.QUALITY_MAPPING
        assert "1080p" in Config.QUALITY_MAPPING
        assert "720p" in Config.QUALITY_MAPPING
        assert "480p" in Config.QUALITY_MAPPING
        assert "360p" in Config.QUALITY_MAPPING
    
    def test_get_download_dir(self):
        """Test download directory creation"""
        download_dir = Config.get_download_dir()
        assert isinstance(download_dir, str)
        assert "YouTube" in download_dir
        
        # Directory should be created
        import os
        assert os.path.exists(download_dir)


class TestYouTubeDownloader:
    """Test YouTube downloader service"""
    
    def test_init(self):
        """Test downloader initialization"""
        downloader = YouTubeDownloader()
        assert downloader.download_dir.exists()
        
        # Test with custom directory
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr('pathlib.Path.mkdir', Mock())
            downloader = YouTubeDownloader("custom_dir")
            assert str(downloader.download_dir) == "custom_dir"
    
    def test_quality_options(self):
        """Test quality options"""
        downloader = YouTubeDownloader()
        assert "best" in downloader.quality_options
        assert "1080p" in downloader.quality_options
        assert "720p" in downloader.quality_options
        assert "480p" in downloader.quality_options
        assert "360p" in downloader.quality_options
    
    @patch('yt_dlp.YoutubeDL')
    def test_get_video_info(self, mock_ydl):
        """Test getting video information"""
        # Mock yt-dlp response
        mock_info = {
            'title': 'Test Video',
            'duration': 120,
            'uploader': 'Test User',
            'upload_date': '20240101',
            'view_count': 1000,
            'thumbnail': 'http://example.com/thumb.jpg',
            'formats': []
        }
        
        mock_instance = Mock()
        mock_instance.extract_info.return_value = mock_info
        mock_ydl.return_value.__enter__.return_value = mock_instance
        
        downloader = YouTubeDownloader()
        result = downloader.get_video_info("http://youtube.com/watch?v=test")
        
        assert result is not None
        assert result['title'] == 'Test Video'
        assert result['duration'] == 120
        assert result['uploader'] == 'Test User'
    
    @patch('yt_dlp.YoutubeDL')
    def test_get_video_info_error(self, mock_ydl):
        """Test error handling when getting video info"""
        mock_instance = Mock()
        mock_instance.extract_info.side_effect = Exception("Test error")
        mock_ydl.return_value.__enter__.return_value = mock_instance
        
        downloader = YouTubeDownloader()
        result = downloader.get_video_info("invalid_url")
        
        assert result is None
    
    def test_validate_video_url(self):
        """Test URL validation"""
        downloader = YouTubeDownloader()
        
        # Valid URLs
        valid_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "http://youtube.com/watch?v=test123",
            "https://youtu.be/abc123",
            "www.youtube.com/watch?v=test",
        ]
        
        for url in valid_urls:
            is_valid, message = downloader.validate_video_url(url)
            assert is_valid is True
        
        # Invalid URLs
        invalid_urls = [
            "",
            "not a url",
            "https://example.com/video",
            "youtube.com",  # No video ID
        ]
        
        for url in invalid_urls:
            is_valid, message = downloader.validate_video_url(url)
            assert is_valid is False
    
    @patch('subprocess.run')
    def test_check_ffmpeg_available(self, mock_run):
        """Test FFmpeg availability check"""
        downloader = YouTubeDownloader()
        
        # FFmpeg available
        mock_run.return_value.returncode = 0
        assert downloader.check_ffmpeg_available() is True
        
        # FFmpeg not available
        mock_run.side_effect = FileNotFoundError()
        assert downloader.check_ffmpeg_available() is False
    
    def test_get_download_progress(self):
        """Test progress information parsing"""
        downloader = YouTubeDownloader()
        
        # Test with complete data
        progress_data = {
            'status': 'downloading',
            'downloaded_bytes': 5000000,
            'total_bytes': 10000000,
            'speed': 1000000,
            'eta': 60,
            'elapsed': 30,
            'filename': 'test_video.mp4.part',
            'tmpfilename': 'test_video.mp4'
        }
        
        result = downloader.get_download_progress(progress_data)
        
        assert result['status'] == 'downloading'
        assert result['percent'] == 50.0
        assert 'MB' in result['downloaded_str']
        assert 'MB' in result['total_str']
        assert 'MB/s' in result['speed_str']
        assert 's' in result['eta_str'] or 'm' in result['eta_str']
        
        # Test with missing total_bytes
        progress_data['total_bytes'] = None
        result = downloader.get_download_progress(progress_data)
        assert result['percent'] == 0
        
        # Test with missing eta
        progress_data['eta'] = None
        result = downloader.get_download_progress(progress_data)
        assert result['eta_str'] == "Unknown"


class TestPlaylistHandler:
    """Test playlist handler"""
    
    def test_init(self):
        """Test playlist handler initialization"""
        handler = PlaylistHandler()
        assert handler.download_dir.exists()
        assert isinstance(handler.downloader, YouTubeDownloader)
    
    @patch('yt_dlp.YoutubeDL')
    def test_get_playlist_info(self, mock_ydl):
        """Test getting playlist information"""
        # Mock yt-dlp response
        mock_info = {
            '_type': 'playlist',
            'title': 'Test Playlist',
            'uploader': 'Test User',
            'playlist_count': 3,
            'id': 'PL1234567890',
            'entries': [
                {
                    'id': 'video1',
                    'title': 'Video 1',
                    'duration': 120,
                    'uploader': 'Test User',
                    'thumbnail': 'http://example.com/thumb1.jpg',
                    'availability': 'public'
                },
                {
                    'id': 'video2',
                    'title': 'Video 2',
                    'duration': 180,
                    'uploader': 'Test User',
                    'thumbnail': 'http://example.com/thumb2.jpg',
                    'availability': 'public'
                }
            ]
        }
        
        mock_instance = Mock()
        mock_instance.extract_info.return_value = mock_info
        mock_ydl.return_value.__enter__.return_value = mock_instance
        
        handler = PlaylistHandler()
        result = handler.get_playlist_info("http://youtube.com/playlist?list=test")
        
        assert result is not None
        assert result['title'] == 'Test Playlist'
        assert result['playlist_count'] == 3
        assert len(result['videos']) == 2
        assert result['videos'][0]['title'] == 'Video 1'
        assert result['videos'][1]['title'] == 'Video 2'
    
    @patch('yt_dlp.YoutubeDL')
    def test_get_playlist_info_error(self, mock_ydl):
        """Test error handling when getting playlist info"""
        mock_instance = Mock()
        mock_instance.extract_info.side_effect = Exception("Test error")
        mock_ydl.return_value.__enter__.return_value = mock_instance
        
        handler = PlaylistHandler()
        result = handler.get_playlist_info("invalid_url")
        
        assert result is None
    
    @patch('downloader.playlist.PlaylistHandler.get_playlist_info')
    @patch('downloader.service.YouTubeDownloader.download_video')
    def test_download_playlist(self, mock_download, mock_get_info):
        """Test playlist download"""
        # Mock playlist info
        mock_playlist_info = {
            'title': 'Test Playlist',
            'videos': [
                {
                    'title': 'Video 1',
                    'webpage_url': 'http://youtube.com/watch?v=video1',
                    'available': True
                },
                {
                    'title': 'Video 2',
                    'webpage_url': 'http://youtube.com/watch?v=video2',
                    'available': True
                }
            ]
        }
        mock_get_info.return_value = mock_playlist_info
        
        # Mock individual video downloads
        mock_download.side_effect = [
            {'success': True, 'filename': 'video1.mp4', 'filepath': '/path/video1.mp4'},
            {'success': False, 'error': 'Download failed'}
        ]
        
        handler = PlaylistHandler()
        result = handler.download_playlist(
            "http://youtube.com/playlist?list=test",
            max_videos=2
        )
        
        assert result['playlist_title'] == 'Test Playlist'
        assert len(result['downloaded']) == 1
        assert len(result['failed']) == 1
        assert result['summary']['total_downloaded'] == 1
        assert result['summary']['total_failed'] == 1
    
    def test_get_playlist_progress(self):
        """Test playlist progress generation"""
        handler = PlaylistHandler()
        
        progress = handler.get_playlist_progress(
            current=5,
            total=20,
            video_title="Test Video",
            status="downloading"
        )
        
        assert progress['current'] == 5
        assert progress['total'] == 20
        assert progress['progress_percent'] == 25.0
        assert progress['video_title'] == "Test Video"
        assert progress['status'] == "downloading"
        assert 'timestamp' in progress
    
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.glob')
    def test_check_existing_downloads(self, mock_glob, mock_exists):
        """Test existing downloads check"""
        # Mock file structure
        mock_exists.return_value = True
        
        mock_file1 = Mock()
        mock_file1.name = "video1.mp4"
        mock_file1.is_file.return_value = True
        mock_file1.stat.return_value.st_size = 1000000
        mock_file1.stat.return_value.st_mtime = 1672531200  # 2023-01-01
        
        mock_file2 = Mock()
        mock_file2.name = "video2.mp4"
        mock_file2.is_file.return_value = True
        mock_file2.stat.return_value.st_size = 2000000
        mock_file2.stat.return_value.st_mtime = 1672617600  # 2023-01-02
        
        mock_glob.return_value = [mock_file1, mock_file2]
        
        handler = PlaylistHandler()
        result = handler.check_existing_downloads("Test Playlist")
        
        assert len(result) == 2
        assert result[0]['filename'] == "video1.mp4"
        assert result[0]['size'] == 1000000
        assert result[1]['filename'] == "video2.mp4"
        assert result[1]['size'] == 2000000


if __name__ == "__main__":
    pytest.main([__file__, "-v"])