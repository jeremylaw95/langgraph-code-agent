import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # API Configuration
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://llms.tessl.io")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "https://llms.tessl.io")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Model Configuration
    DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "evals-anthropic/claude-3-5-sonnet-20241022")
    FAST_MODEL = os.getenv("FAST_MODEL", "evals-anthropic/claude-3-5-haiku-20241022")
    
    # Agent Configuration
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "3"))
    DEFAULT_TECH_STACK = os.getenv("DEFAULT_TECH_STACK", "python")
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    def validate(self):
        """Validate configuration."""
        issues = []
        
        if not self.OPENAI_API_KEY and not self.ANTHROPIC_API_KEY:
            issues.append("No API keys configured. Set OPENAI_API_KEY or ANTHROPIC_API_KEY")
        
        if self.MAX_ITERATIONS < 1 or self.MAX_ITERATIONS > 10:
            issues.append("MAX_ITERATIONS should be between 1 and 10")
        
        return issues

config = Config()

# Validate configuration on import
validation_issues = config.validate()
if validation_issues:
    print("⚠️  Configuration Issues:")
    for issue in validation_issues:
        print(f"   - {issue}")
    print("   Please check your .env file")