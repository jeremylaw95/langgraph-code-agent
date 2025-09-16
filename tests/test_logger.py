"""Unit tests for the logger module."""

import logging
import sys
import pytest
from io import StringIO
from unittest.mock import patch
from src.utils.logger import setup_logger, logger


class TestSetupLogger:
    """Test suite for setup_logger function."""
    
    def test_setup_logger_default_params(self):
        """Test setup_logger with default parameters."""
        test_logger = setup_logger()
        
        assert test_logger.name == "agent"
        assert test_logger.level == logging.INFO
        assert len(test_logger.handlers) == 1
        assert isinstance(test_logger.handlers[0], logging.StreamHandler)
    
    def test_setup_logger_custom_name_and_level(self):
        """Test setup_logger with custom name and level."""
        test_logger = setup_logger("custom_logger", "DEBUG")
        
        assert test_logger.name == "custom_logger"
        assert test_logger.level == logging.DEBUG
    
    def test_setup_logger_case_insensitive_level(self):
        """Test that log level is case insensitive."""
        test_logger = setup_logger("test", "debug")
        assert test_logger.level == logging.DEBUG
        
        test_logger = setup_logger("test", "WARNING")
        assert test_logger.level == logging.WARNING
    
    def test_setup_logger_logging_output(self):
        """Test that logger produces expected output."""
        captured_output = StringIO()
        
        with patch('sys.stdout', captured_output):
            test_logger = setup_logger("test_output", "INFO")
            test_logger.info("Test message")
        
        output = captured_output.getvalue()
        assert "test_output" in output
        assert "INFO" in output
        assert "Test message" in output
    
    def test_setup_logger_level_filtering(self):
        """Test that log level filtering works correctly."""
        captured_output = StringIO()
        
        with patch('sys.stdout', captured_output):
            test_logger = setup_logger("test_filter", "WARNING")
            
            test_logger.debug("Debug message")    # Should not appear
            test_logger.info("Info message")      # Should not appear
            test_logger.warning("Warning message")  # Should appear
        
        output = captured_output.getvalue()
        assert "Debug message" not in output
        assert "Info message" not in output
        assert "Warning message" in output


class TestGlobalLogger:
    """Test suite for the global logger instance."""
    
    def test_global_logger_exists(self):
        """Test that global logger instance exists and works."""
        assert logger is not None
        assert isinstance(logger, logging.Logger)
        assert logger.name == "agent"
        assert len(logger.handlers) >= 1
    
    def test_global_logger_can_log(self):
        """Test that global logger can produce log output."""
        try:
            logger.info("Global logger test message")
            logger.warning("Global logger warning")
            logger.error("Global logger error")
            assert True  # If we get here without exception, the logger works
        except Exception as e:
            pytest.fail(f"Logger failed to log messages: {e}")
    
    def test_multiple_loggers_independence(self):
        """Test that multiple loggers work independently."""
        captured_output = StringIO()
        
        with patch('sys.stdout', captured_output):
            logger1 = setup_logger("logger1", "DEBUG")
            logger2 = setup_logger("logger2", "WARNING")
            
            logger1.debug("Debug from logger1")
            logger1.warning("Warning from logger1")
            logger2.debug("Debug from logger2")  # Should not appear
            logger2.warning("Warning from logger2")
        
        output = captured_output.getvalue()
        assert "Debug from logger1" in output
        assert "Warning from logger1" in output
        assert "Debug from logger2" not in output  # Filtered out
        assert "Warning from logger2" in output


if __name__ == "__main__":
    pytest.main([__file__, "-v"])