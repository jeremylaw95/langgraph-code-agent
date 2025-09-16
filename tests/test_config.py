"""Unit tests for the configuration module."""

import pytest
from unittest.mock import patch
from src.utils.config import Config, config


class TestConfig:
    """Test suite for Config class."""
    
    def test_config_has_expected_attributes(self):
        """Test Config class has expected attributes."""
        test_config = Config()
        
        assert hasattr(test_config, 'OPENAI_BASE_URL')
        assert hasattr(test_config, 'OPENAI_API_KEY')
        assert hasattr(test_config, 'ANTHROPIC_BASE_URL')
        assert hasattr(test_config, 'ANTHROPIC_API_KEY')
        assert hasattr(test_config, 'DEFAULT_MODEL')
        assert hasattr(test_config, 'FAST_MODEL')
        assert hasattr(test_config, 'MAX_ITERATIONS')
        assert hasattr(test_config, 'DEFAULT_TECH_STACK')
        assert hasattr(test_config, 'LOG_LEVEL')
        assert hasattr(test_config, 'validate')
    
    def test_config_max_iterations_is_int(self):
        """Test that MAX_ITERATIONS is an integer."""
        test_config = Config()
        assert isinstance(test_config.MAX_ITERATIONS, int)
        assert test_config.MAX_ITERATIONS >= 1
    
    def test_config_default_values_exist(self):
        """Test that config has reasonable default values."""
        test_config = Config()
        
        assert test_config.OPENAI_BASE_URL is not None
        assert test_config.ANTHROPIC_BASE_URL is not None
        assert test_config.DEFAULT_MODEL is not None
        assert test_config.FAST_MODEL is not None
        assert test_config.DEFAULT_TECH_STACK is not None
        assert test_config.LOG_LEVEL is not None
    
    def test_validate_with_no_api_keys(self):
        """Test validation when no API keys are set."""
        test_config = Config()
        
        original_openai_key = test_config.OPENAI_API_KEY
        original_anthropic_key = test_config.ANTHROPIC_API_KEY
        
        test_config.OPENAI_API_KEY = None
        test_config.ANTHROPIC_API_KEY = None
        
        issues = test_config.validate()
        
        # Restore original keys
        test_config.OPENAI_API_KEY = original_openai_key
        test_config.ANTHROPIC_API_KEY = original_anthropic_key
        
        assert len(issues) >= 1
        assert any("No API keys configured" in issue for issue in issues)
    
    def test_validate_with_api_key(self):
        """Test validation with at least one API key."""
        test_config = Config()
        
        original_openai_key = test_config.OPENAI_API_KEY
        original_anthropic_key = test_config.ANTHROPIC_API_KEY
        
        test_config.OPENAI_API_KEY = "test-openai-key"
        test_config.ANTHROPIC_API_KEY = None
        
        issues = test_config.validate()
        
        # Restore original keys
        test_config.OPENAI_API_KEY = original_openai_key
        test_config.ANTHROPIC_API_KEY = original_anthropic_key
        
        # Should not complain about missing API keys
        assert not any("No API keys configured" in issue for issue in issues)
    
    def test_validate_max_iterations_boundaries(self):
        """Test validation of MAX_ITERATIONS boundaries."""
        test_config = Config()
        
        original_max_iterations = test_config.MAX_ITERATIONS
        original_openai_key = test_config.OPENAI_API_KEY
        
        test_config.OPENAI_API_KEY = "test-key"  # Avoid API key error
        
        # Test too low
        test_config.MAX_ITERATIONS = 0
        issues = test_config.validate()
        assert any("MAX_ITERATIONS should be between 1 and 10" in issue for issue in issues)
        
        # Test too high
        test_config.MAX_ITERATIONS = 15
        issues = test_config.validate()
        assert any("MAX_ITERATIONS should be between 1 and 10" in issue for issue in issues)
        
        # Test valid range
        test_config.MAX_ITERATIONS = 5
        issues = test_config.validate()
        assert not any("MAX_ITERATIONS should be between" in issue for issue in issues)
        
        # Restore original values
        test_config.MAX_ITERATIONS = original_max_iterations
        test_config.OPENAI_API_KEY = original_openai_key
    
    def test_global_config_instance(self):
        """Test that global config instance is available."""
        assert isinstance(config, Config)
        assert hasattr(config, 'validate')
        assert hasattr(config, 'OPENAI_API_KEY')
        assert hasattr(config, 'MAX_ITERATIONS')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])