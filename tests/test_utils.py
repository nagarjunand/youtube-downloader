"""
Test utility functions
"""

import pytest
from pathlib import Path
import tempfile
import os

from downloader.utils import (
    sanitize_filename,
    validate_url,
    format_size,
    ensure_directory,
    is_playlist_url,
    parse_duration
)


class TestSanitizeFilename:
    """Test filename sanitization"""
    
    def test_basic_filename(self):
        """Test basic filename sanitization"""
        result = sanitize_filename("My Video Title.mp4")
        assert result == "My_Video_Title.mp4"
    
    def test_invalid_characters(self):
        """Test removal of invalid characters"""
        result = sanitize_filename('Video: "Special" <Characters> | In/File\Name?.mp4')
        assert ':' not in result
        assert '"' not in result
        assert '<' not in result
        assert '>' not in result
        assert '|' not in result
        assert '/' not in result
        assert '\\' not in result
        assert '?' not in result
    
    def test_leading_trailing(self):
        """Test removal of leading/trailing spaces and dots"""
        result = sanitize_filename("  ..my video..  .mp4")
        assert result == "my_video.mp4"
    
    def test_length_limit(self):
        """Test filename length limiting"""
        long_name = "a" * 300 + ".mp4"
        result = sanitize_filename(long_name, max_length=200)
        assert len(result) <= 200
        assert result.endswith(".mp4")
    
    def test_empty_filename(self):
        """Test empty filename handling"""
        result = sanitize_filename("")
        assert result == "untitled_video"


class TestValidateUrl:
    """Test URL validation"""
    
    def test_valid_video_url(self):
        """Test valid video URLs"""
        urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "http://youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "www.youtube.com/watch?v=dQw4w9WgXcQ",
        ]
        
        for url in urls:
            is_valid, message = validate_url(url)
            assert is_valid is True
            assert "Valid" in message
    
    def test_valid_playlist_url(self):
        """Test valid playlist URLs"""
        urls = [
            "https://www.youtube.com/playlist?list=PL1234567890",
            "http://youtube.com/playlist?list=PL1234567890",
            "https://www.youtube.com/watch?v=abc123&list=PL1234567890",
        ]
        
        for url in urls:
            is_valid, message = validate_url(url)
            assert is_valid is True
            assert "Valid" in message
    
    def test_invalid_urls(self):
        """Test invalid URLs"""
        urls = [
            "",
            "not a url",
            "https://example.com/video",
            "https://vimeo.com/123456",
            "youtube.com",  # No video ID
        ]
        
        for url in urls:
            is_valid, message = validate_url(url)
            assert is_valid is False
            assert "Invalid" in message or "Please enter" in message


class TestFormatSize:
    """Test file size formatting"""
    
    def test_bytes(self):
        """Test bytes formatting"""
        assert format_size(0) == "0 B"
        assert format_size(500) == "500.00 B"
    
    def test_kilobytes(self):
        """Test kilobytes formatting"""
        assert format_size(1024) == "1.00 KB"
        assert format_size(2048) == "2.00 KB"
    
    def test_megabytes(self):
        """Test megabytes formatting"""
        assert format_size(1024 * 1024) == "1.00 MB"
        assert format_size(5 * 1024 * 1024) == "5.00 MB"
    
    def test_gigabytes(self):
        """Test gigabytes formatting"""
        assert format_size(1024 * 1024 * 1024) == "1.00 GB"
        assert format_size(2.5 * 1024 * 1024 * 1024) == "2.50 GB"


class TestEnsureDirectory:
    """Test directory creation"""
    
    def test_create_directory(self):
        """Test directory creation"""
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir) / "test_subdir"
            result = ensure_directory(str(test_dir))
            
            assert result is True
            assert test_dir.exists()
            assert test_dir.is_dir()
    
    def test_existing_directory(self):
        """Test existing directory handling"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Directory already exists
            result = ensure_directory(temp_dir)
            assert result is True


class TestPlaylistUrlDetection:
    """Test playlist URL detection"""
    
    def test_playlist_urls(self):
        """Test playlist URL detection"""
        playlist_urls = [
            "https://www.youtube.com/playlist?list=PL1234567890",
            "http://youtube.com/playlist?list=PL1234567890",
            "https://www.youtube.com/watch?v=abc123&list=PL1234567890",
            "https://youtube.com/playlist?list=PL1234567890&index=5",
        ]
        
        for url in playlist_urls:
            assert is_playlist_url(url) is True
    
    def test_non_playlist_urls(self):
        """Test non-playlist URL detection"""
        non_playlist_urls = [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/dQw4w9WgXcQ",
            "https://www.youtube.com/",
            "https://example.com/video",
        ]
        
        for url in non_playlist_urls:
            assert is_playlist_url(url) is False


class TestParseDuration:
    """Test duration parsing"""
    
    def test_seconds(self):
        """Test seconds parsing"""
        assert parse_duration(0) == "0s"
        assert parse_duration(30) == "30s"
        assert parse_duration(59) == "59s"
    
    def test_minutes(self):
        """Test minutes parsing"""
        assert parse_duration(60) == "1m 0s"
        assert parse_duration(125) == "2m 5s"
        assert parse_duration(3599) == "59m 59s"
    
    def test_hours(self):
        """Test hours parsing"""
        assert parse_duration(3600) == "1h 0m 0s"
        assert parse_duration(3661) == "1h 1m 1s"
        assert parse_duration(7325) == "2h 2m 5s"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])