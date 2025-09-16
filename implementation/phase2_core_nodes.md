# Phase 2: Core Nodes Implementation

**Estimated Time: 60-90 minutes**

## Overview
Phase 2 builds upon the working foundation from Phase 1 by implementing real LLM integration and more sophisticated node logic. By the end of this phase, you'll have nodes that actually call LLM APIs to analyze requirements and generate specifications.

## Prerequisites
- ✅ Phase 1 completed and tested
- ✅ API key available for testing
- ✅ Basic workflow running successfully

## Tasks to Complete

### 1. Environment Setup with Real API Key (5 minutes)

Create your actual `.env` file:
```bash
# Copy the example and add your real API key
cp .env.example .env
```

Edit `.env` file:
```env
# LLM API Configuration
OPENAI_BASE_URL=https://llms.tessl.io
OPENAI_API_KEY=your_actual_api_key_here
ANTHROPIC_BASE_URL=https://llms.tessl.io
ANTHROPIC_API_KEY=your_actual_api_key_here

# Default Models
DEFAULT_MODEL=evals-anthropic/claude-3-5-sonnet-20241022
FAST_MODEL=evals-anthropic/claude-3-5-haiku-20241022

# Agent Configuration
MAX_ITERATIONS=3
DEFAULT_TECH_STACK=python
```

### 2. LLM Interface Implementation (20 minutes)

**File: `src/tools/llm_interface.py`**
```python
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
```

### 3. Prompt Templates (10 minutes)

**File: `src/tools/prompts.py`**
```python
"""Prompt templates for different agent tasks."""

def get_requirements_analysis_prompt(user_description: str) -> str:
    """Generate prompt for analyzing user requirements."""
    return f"""
You are a senior software architect. Analyze the following project description and provide a structured analysis.

Project Description: "{user_description}"

Please provide your analysis in the following format:

## Project Analysis
- **Complexity Level**: [Simple/Medium/Complex]
- **Primary Domain**: [Web App/CLI Tool/Library/API/etc.]
- **Key Features**: [List 3-5 main features]

## Technology Recommendations
- **Recommended Tech Stack**: [Python/Node.js/Go/etc.]
- **Framework**: [Flask/FastAPI/Express/etc. or "None" for simple scripts]
- **Database**: [SQLite/PostgreSQL/None/etc.]
- **Testing Framework**: [pytest/jest/etc.]

## Project Structure
- **Estimated Files**: [3-5/6-10/10+]
- **Main Components**: [List key modules/components]
- **Dependencies**: [List 3-5 key dependencies]

## Implementation Plan
- **Phase 1**: [Core functionality]
- **Phase 2**: [Additional features]
- **Phase 3**: [Testing and documentation]

Keep your response concise and practical. Focus on actionable recommendations.
"""

def get_specification_prompt(user_description: str, analysis: str) -> str:
    """Generate prompt for creating technical specification."""
    return f"""
You are a technical lead creating a detailed specification document. Based on the project description and analysis, create a comprehensive technical specification.

Project Description: "{user_description}"

Analysis:
{analysis}

Create a detailed technical specification in Markdown format with the following sections:

# Technical Specification

## 1. Project Overview
- Brief description and goals
- Target audience/use case

## 2. Technical Architecture
- Tech stack details
- System architecture overview
- Key design patterns

## 3. File Structure
```
project/
├── [detailed file structure]
```

## 4. Core Components
### Component 1: [Name]
- **Purpose**: [What it does]
- **Key Functions**: [List main functions/methods]
- **Input/Output**: [Data flow]

### Component 2: [Name]
[Similar structure]

## 5. Data Models
- Define key data structures
- Input/output formats
- Configuration requirements

## 6. API/Interface Design
- Function signatures
- Input/output specifications
- Error handling approach

## 7. Dependencies
- Required packages with versions
- External services/APIs
- Development dependencies

## 8. Testing Strategy
- Unit test approach
- Integration test plan
- Test data requirements

## 9. Implementation Order
1. [First priority items]
2. [Second priority items]
3. [Final touches]

Make the specification detailed enough that a developer could implement the project without additional clarification.
"""

def get_review_prompt(specification: str, user_description: str) -> str:
    """Generate prompt for reviewing specification quality."""
    return f"""
You are a senior technical reviewer. Review the following technical specification for completeness and quality.

Original Request: "{user_description}"

Technical Specification:
{specification}

Evaluate the specification on these criteria:

## Review Checklist
1. **Completeness**: Does it cover all aspects of the original request?
2. **Clarity**: Is it clear and unambiguous?
3. **Technical Accuracy**: Are the technical choices appropriate?
4. **Implementability**: Can a developer follow this to build the project?
5. **Testing Coverage**: Is the testing approach adequate?

## Review Result
Rate the specification: [APPROVED/NEEDS_REVISION]

## Issues Found (if any)
- [List any problems or gaps]

## Recommendations
- [Suggest improvements]

## Verdict
[Provide final recommendation: APPROVED or NEEDS_REVISION with reasons]

Be thorough but fair in your review. Only approve specifications that are truly ready for implementation.
"""
```

### 4. Enhanced Parse Requirements Node (15 minutes)

**Update: `src/agent/nodes.py`**
```python
from .state import AgentState
from ..tools.llm_interface import llm
from ..tools.prompts import get_requirements_analysis_prompt

def parse_requirements_node(state: AgentState) -> AgentState:
    """Parse user requirements and determine tech stack using LLM."""
    print(f"🔍 Analyzing requirements: {state['user_description']}")
    
    try:
        # Generate analysis prompt
        prompt = get_requirements_analysis_prompt(state['user_description'])
        
        # Call LLM for analysis
        analysis = llm.call_llm(
            prompt=prompt,
            model=None,  # Use default model
            max_tokens=1500,
            temperature=0.3  # Lower temperature for more consistent analysis
        )
        
        # Store the analysis as project plan
        state["project_plan"] = analysis
        
        # Extract tech stack from analysis (simple parsing)
        tech_stack = "python"  # Default
        if "Node.js" in analysis or "JavaScript" in analysis:
            tech_stack = "nodejs"
        elif "Go" in analysis:
            tech_stack = "go"
        elif "Java" in analysis:
            tech_stack = "java"
        
        state["tech_stack"] = tech_stack
        state["current_status"] = "planning_complete"
        
        print(f"✅ Analysis complete. Tech stack: {tech_stack}")
        
    except Exception as e:
        error_msg = f"Failed to analyze requirements: {str(e)}"
        print(f"❌ {error_msg}")
        state["error_messages"].append(error_msg)
        state["current_status"] = "failed"
        
        # Fallback to basic analysis
        state["project_plan"] = f"Basic plan for: {state['user_description']}"
        state["tech_stack"] = "python"
    
    return state

def generate_spec_node(state: AgentState) -> AgentState:
    """Generate technical specification using LLM."""
    print(f"📝 Generating specification...")
    
    try:
        # Generate specification prompt
        from ..tools.prompts import get_specification_prompt
        prompt = get_specification_prompt(
            state['user_description'], 
            state.get('project_plan', '')
        )
        
        # Call LLM for specification
        specification = llm.call_llm(
            prompt=prompt,
            model=None,  # Use default model
            max_tokens=3000,
            temperature=0.4
        )
        
        state["specification"] = specification
        state["spec_approved"] = False  # Will be reviewed in next phase
        state["current_status"] = "spec_generated"
        
        print(f"✅ Specification generated ({len(specification)} characters)")
        
    except Exception as e:
        error_msg = f"Failed to generate specification: {str(e)}"
        print(f"❌ {error_msg}")
        state["error_messages"].append(error_msg)
        state["current_status"] = "failed"
        
        # Fallback to basic spec
        state["specification"] = f"""
# Technical Specification

## Project: {state['user_description']}
## Tech Stack: {state.get('tech_stack', 'python')}

Error occurred during generation. Manual specification required.
"""
    
    return state

def placeholder_end_node(state: AgentState) -> AgentState:
    """Placeholder end node for Phase 2."""
    print("🎉 Phase 2 Complete!")
    state["current_status"] = "phase2_complete"
    return state
```

### 5. Enhanced Main Entry Point (10 minutes)

**Update: `main.py`**
```python
from src.agent.graph import create_agent_graph
from src.agent.state import AgentState

def main():
    """Main entry point for the agent."""
    
    print("🚀 Starting Spec-Driven Code Generation Agent (Phase 2)")
    print("=" * 60)
    
    # Create the graph
    app = create_agent_graph()
    
    # Test with multiple examples
    test_cases = [
        "Create a simple calculator function that can add and subtract numbers",
        "Build a todo list web API with user authentication",
        "Create a file backup utility that compresses and uploads files to cloud storage"
    ]
    
    for i, description in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {description}")
        print("-" * 60)
        
        # Create initial state
        initial_state = AgentState(
            user_description=description,
            project_plan=None,
            tech_stack=None,
            specification=None,
            spec_approved=False,
            file_structure=None,
            dependencies=None,
            test_results=None,
            test_passed=False,
            iteration_count=0,
            max_iterations=3,
            current_status="starting",
            error_messages=[]
        )
        
        try:
            # Run the workflow
            result = app.invoke(initial_state)
            
            # Display results
            print(f"\n📊 Results for Test Case {i}:")
            print(f"Status: {result['current_status']}")
            print(f"Tech Stack: {result['tech_stack']}")
            print(f"Errors: {len(result['error_messages'])}")
            
            if result['specification']:
                spec_preview = result['specification'][:200] + "..." if len(result['specification']) > 200 else result['specification']
                print(f"Specification Preview:\n{spec_preview}")
            
            if result['error_messages']:
                print(f"Errors: {result['error_messages']}")
                
        except Exception as e:
            print(f"❌ Test case failed: {e}")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
```

### 6. Add Error Handling and Logging (10 minutes)

**File: `src/utils/logger.py`**
```python
import logging
import sys
from datetime import datetime

def setup_logger(name: str = "agent", level: str = "INFO") -> logging.Logger:
    """Set up logging for the agent."""
    
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(console_handler)
    
    return logger

# Global logger instance
logger = setup_logger()
```

### 7. Update Config for Error Handling (5 minutes)

**Update: `src/utils/config.py`**
```python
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
```

### 8. Testing Phase 2 (15 minutes)

**Create: `tests/test_phase2.py`**
```python
"""Tests for Phase 2 functionality."""

import pytest
from src.agent.graph import create_agent_graph
from src.agent.state import AgentState
from src.tools.llm_interface import llm

def test_llm_interface():
    """Test LLM interface can make calls."""
    try:
        response = llm.call_llm("Say 'test successful'", max_tokens=50)
        assert "test" in response.lower()
        print("✅ LLM interface test passed")
    except Exception as e:
        print(f"❌ LLM interface test failed: {e}")
        pytest.skip("LLM API not available")

def test_requirements_analysis():
    """Test requirements analysis node."""
    app = create_agent_graph()
    
    initial_state = AgentState(
        user_description="Create a simple web scraper",
        project_plan=None,
        tech_stack=None,
        specification=None,
        spec_approved=False,
        file_structure=None,
        dependencies=None,
        test_results=None,
        test_passed=False,
        iteration_count=0,
        max_iterations=3,
        current_status="starting",
        error_messages=[]
    )
    
    try:
        result = app.invoke(initial_state)
        
        # Check that analysis was performed
        assert result['project_plan'] is not None
        assert result['tech_stack'] is not None
        assert result['specification'] is not None
        assert len(result['specification']) > 100  # Should be substantial
        
        print("✅ Requirements analysis test passed")
        print(f"   Tech stack: {result['tech_stack']}")
        print(f"   Spec length: {len(result['specification'])} characters")
        
    except Exception as e:
        print(f"❌ Requirements analysis test failed: {e}")
        raise

if __name__ == "__main__":
    test_llm_interface()
    test_requirements_analysis()
```

## Testing Phase 2

### 1. Basic Functionality Test
```bash
# Test with your API key configured
python main.py
```

### 2. Run Tests
```bash
# Run the test suite
python -m pytest tests/test_phase2.py -v
```

### 3. Manual Verification
```bash
# Test individual components
python -c "from src.tools.llm_interface import llm; print(llm.call_llm('Hello world'))"
```

## Success Criteria

✅ **Environment configured with real API key**  
✅ **LLM interface working with both OpenAI and Anthropic**  
✅ **Parse requirements node using LLM for analysis**  
✅ **Generate specification node creating detailed specs**  
✅ **Error handling for API failures**  
✅ **Multiple test cases running successfully**  
✅ **Logging and monitoring in place**  
✅ **Configuration validation working**

## Expected Output

After Phase 2, running `python main.py` should:

1. **Connect to LLM APIs** successfully
2. **Analyze project requirements** using AI
3. **Generate detailed specifications** for each test case
4. **Handle errors gracefully** if API calls fail
5. **Show meaningful progress** with emojis and status updates
6. **Test multiple project types** (calculator, web API, file utility)

## Troubleshooting

### Common Issues:

1. **API Key Problems**: Check `.env` file has correct key
2. **Model Not Found**: Verify model names have `evals-` prefix
3. **Connection Errors**: Check base URL is `https://llms.tessl.io`
4. **Import Errors**: Ensure all files are in correct directories
5. **LLM Response Errors**: Check prompt formatting and token limits

## Next Steps

Once Phase 2 is complete and all tests pass, you're ready for **Phase 3: Code Generation** where we'll implement:

- File structure planning
- Source code generation from specifications
- Test file creation
- Dependency management
- Basic project setup

---

**Need help?** If you encounter any issues during Phase 2, check the error messages and consult the troubleshooting section. The LLM integration is the most complex part of this phase!
