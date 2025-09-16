# LLM API wrapper - placeholder for Phase 1
import openai
import anthropic
from typing import Optional, Dict, Any
from ..utils.config import config

class LLMInterface:
    """Unified interface for LLM API calls."""
    
    def __init__(self):
        # Initialize OpenAI client
        self.openai_client = openai.OpenAI(
            api_key=config.OPENAI_API_KEY,
            base_url=config.OPENAI_BASE_URL
        )
        
        # Initialize Anthropic client
        self.anthropic_client = anthropic.Anthropic(
            api_key=config.ANTHROPIC_API_KEY,
            base_url=config.ANTHROPIC_BASE_URL
        )
    
    def call_llm(
        self, 
        prompt: str, 
        model: Optional[str] = None,
        max_tokens: int = 2000,
        temperature: float = 0.7
    ) -> str:
        """Make an LLM API call with error handling."""
        
        if model is None:
            model = config.DEFAULT_MODEL
        
        try:
            if model.startswith("evals-openai/"):
                return self._call_openai(prompt, model, max_tokens, temperature)
            elif model.startswith("evals-anthropic/"):
                return self._call_anthropic(prompt, model, max_tokens, temperature)
            else:
                raise ValueError(f"Unsupported model: {model}")
                
        except Exception as e:
            print(f"LLM API Error: {e}")
            return f"Error: Failed to generate response - {str(e)}"
    
    def _call_openai(self, prompt: str, model: str, max_tokens: int, temperature: float) -> str:
        """Call OpenAI API."""
        response = self.openai_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content
    
    def _call_anthropic(self, prompt: str, model: str, max_tokens: int, temperature: float) -> str:
        """Call Anthropic API."""
        response = self.anthropic_client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text

# Global instance for easy import
llm = LLMInterface()