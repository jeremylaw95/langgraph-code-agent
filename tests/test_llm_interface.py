"""Unit tests for the LLM interface module."""

import pytest
from unittest.mock import Mock, patch
from src.tools.llm_interface import LLMInterface, llm


class TestLLMInterface:
    """Test suite for LLMInterface class."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        self.llm_interface = LLMInterface()
    
    def test_llm_interface_initialization(self):
        """Test that LLM interface initializes properly."""
        assert hasattr(self.llm_interface, 'openai_client')
        assert hasattr(self.llm_interface, 'anthropic_client')
        assert hasattr(self.llm_interface, 'call_llm')
    
    def test_global_llm_instance(self):
        """Test that global llm instance is available."""
        assert isinstance(llm, LLMInterface)
    
    @patch('src.tools.llm_interface.openai.OpenAI')
    @patch('src.tools.llm_interface.anthropic.Anthropic')
    def test_call_llm_with_anthropic_model(self, mock_anthropic, mock_openai):
        """Test LLM call with Anthropic model."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.content = [Mock(text="Test response from Anthropic")]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.return_value = mock_client
        
        llm_interface = LLMInterface()
        
        result = llm_interface.call_llm(
            "Test prompt", 
            model="evals-anthropic/claude-3-5-sonnet-20241022"
        )
        
        assert result == "Test response from Anthropic"
        mock_client.messages.create.assert_called_once()
    
    @patch('src.tools.llm_interface.openai.OpenAI')
    @patch('src.tools.llm_interface.anthropic.Anthropic')
    def test_call_llm_with_openai_model(self, mock_anthropic, mock_openai):
        """Test LLM call with OpenAI model."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content="Test response from OpenAI"))]
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        llm_interface = LLMInterface()
        
        result = llm_interface.call_llm(
            "Test prompt", 
            model="evals-openai/gpt-4"
        )
        
        assert result == "Test response from OpenAI"
        mock_client.chat.completions.create.assert_called_once()
    
    def test_call_llm_unsupported_model(self):
        """Test LLM call with unsupported model raises error."""
        result = self.llm_interface.call_llm("Test prompt", model="unsupported-model")
        assert "Error: Failed to generate response" in result
        assert "Unsupported model" in result
    
    @patch('src.tools.llm_interface.anthropic.Anthropic')
    def test_call_llm_api_error(self, mock_anthropic):
        """Test LLM call handles API errors gracefully."""
        mock_client = Mock()
        mock_client.messages.create.side_effect = Exception("API Error")
        mock_anthropic.return_value = mock_client
        
        llm_interface = LLMInterface()
        
        result = llm_interface.call_llm(
            "Test prompt", 
            model="evals-anthropic/claude-3-5-sonnet-20241022"
        )
        
        assert "Error: Failed to generate response" in result
        assert "API Error" in result
    
    def test_call_llm_default_parameters(self):
        """Test that default parameters are used when not specified."""
        with patch.object(self.llm_interface, '_call_anthropic') as mock_call:
            mock_call.return_value = "Default test response"
            
            result = self.llm_interface.call_llm("Test prompt")
            
            # Should use default model (Anthropic)
            mock_call.assert_called_once_with(
                "Test prompt", 
                "evals-anthropic/claude-3-5-sonnet-20241022", 
                2000, 
                0.7
            )
            assert result == "Default test response"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])