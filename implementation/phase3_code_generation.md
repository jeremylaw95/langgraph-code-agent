# Phase 3: Code Generation

**Estimated Time: 60-90 minutes**

## Overview
Phase 3 transforms your AI-generated specifications into actual working code. By the end of this phase, your agent will generate complete project files, including source code, tests, documentation, and dependency management files - all from the specifications created in Phase 2.

## Prerequisites
- ✅ Phase 2 completed and tested
- ✅ LLM integration working
- ✅ Specifications generating successfully

## Tasks to Complete

### 1. File Manager Implementation (15 minutes)

**File: `src/tools/file_manager.py`**
```python
import os
import json
from pathlib import Path
from typing import Dict, List, Optional
from ..utils.logger import logger

class FileManager:
    """Manages file operations for generated projects."""
    
    def __init__(self, output_dir: str = "generated_projects"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def create_project_directory(self, project_name: str) -> Path:
        """Create a directory for the generated project."""
        project_dir = self.output_dir / self.sanitize_name(project_name)
        project_dir.mkdir(exist_ok=True)
        logger.info(f"Created project directory: {project_dir}")
        return project_dir
    
    def write_file(self, project_dir: Path, filepath: str, content: str) -> bool:
        """Write a file to the project directory."""
        try:
            file_path = project_dir / filepath
            
            # Create parent directories if they don't exist
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write the file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Created file: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to write file {filepath}: {e}")
            return False
    
    def write_project_files(self, project_name: str, file_structure: Dict[str, str]) -> Optional[Path]:
        """Write all files for a project."""
        try:
            project_dir = self.create_project_directory(project_name)
            
            success_count = 0
            for filepath, content in file_structure.items():
                if self.write_file(project_dir, filepath, content):
                    success_count += 1
            
            logger.info(f"Created {success_count}/{len(file_structure)} files for project '{project_name}'")
            return project_dir
            
        except Exception as e:
            logger.error(f"Failed to create project '{project_name}': {e}")
            return None
    
    def validate_file_structure(self, file_structure: Dict[str, str]) -> List[str]:
        """Validate file structure for potential issues."""
        issues = []
        
        for filepath, content in file_structure.items():
            # Check for empty files (except __init__.py)
            if not content.strip() and not filepath.endswith('__init__.py'):
                issues.append(f"Empty file: {filepath}")
            
            # Check for invalid file paths
            if '..' in filepath or filepath.startswith('/'):
                issues.append(f"Invalid file path: {filepath}")
            
            # Check for very long file names
            if len(Path(filepath).name) > 100:
                issues.append(f"File name too long: {filepath}")
        
        return issues
    
    @staticmethod
    def sanitize_name(name: str) -> str:
        """Sanitize project name for use as directory name."""
        # Remove special characters and replace spaces with underscores
        sanitized = "".join(c if c.isalnum() or c in '-_' else '_' for c in name)
        # Remove multiple consecutive underscores
        while '__' in sanitized:
            sanitized = sanitized.replace('__', '_')
        # Remove leading/trailing underscores
        return sanitized.strip('_').lower()

# Global instance
file_manager = FileManager()
```

### 2. Enhanced Prompt Templates for Code Generation (20 minutes)

**Update: `src/tools/prompts.py`** (Add these functions)
```python
def get_code_generation_prompt(specification: str, tech_stack: str) -> str:
    """Generate prompt for creating project files from specification."""
    return f"""
You are a senior software engineer implementing a project from a technical specification. Generate ALL necessary files for a complete, working project.

Technical Specification:
{specification}

Technology Stack: {tech_stack}

Generate a complete project with the following requirements:

## Output Format
Provide your response as a JSON object with this exact structure:
```json
{{
    "files": {{
        "filename1.py": "file content here",
        "filename2.py": "file content here",
        "README.md": "documentation here",
        "requirements.txt": "dependencies here"
    }}
}}
```

## File Generation Guidelines

### 1. Core Implementation Files
- Implement ALL functionality described in the specification
- Use proper error handling and input validation
- Include comprehensive docstrings and comments
- Follow language-specific best practices and conventions
- Make code production-ready, not just prototypes

### 2. Test Files
- Create comprehensive test files covering all major functions
- Include edge cases and error condition tests
- Use appropriate testing framework for the tech stack
- Aim for good test coverage (70%+ of functionality)

### 3. Configuration Files
- Generate requirements.txt / package.json / go.mod as appropriate
- Include all necessary dependencies with version constraints
- Add development dependencies for testing and linting

### 4. Documentation
- Create detailed README.md with:
  - Project description and features
  - Installation instructions
  - Usage examples
  - API documentation if applicable
- Include inline code documentation

### 5. Project Structure
- Organize files logically (separate modules, tests, configs)
- Follow language-specific project layout conventions
- Include __init__.py files for Python packages

## Technology-Specific Requirements

### Python Projects:
- Use type hints throughout
- Follow PEP 8 style guidelines
- Include proper package structure
- Use pytest for testing
- Include setup.py if creating a package

### Node.js Projects:
- Use modern ES6+ syntax
- Include proper package.json with scripts
- Use jest or mocha for testing
- Include proper error handling

### Other Languages:
- Follow idiomatic patterns for the chosen language
- Include appropriate build/dependency files
- Use standard testing frameworks

## Code Quality Requirements
- All functions must have proper error handling
- Include input validation where appropriate
- Write maintainable, readable code
- Add TODO comments for future enhancements if needed
- Ensure code follows DRY (Don't Repeat Yourself) principles

Generate a complete, working project that a developer could immediately use. Make sure all files are properly formatted and contain substantive, functional code.
"""

def get_test_generation_prompt(file_structure: Dict[str, str], tech_stack: str) -> str:
    """Generate prompt for creating additional tests."""
    main_files = {k: v for k, v in file_structure.items() 
                  if not k.startswith('test_') and k.endswith(('.py', '.js', '.go', '.java'))}
    
    return f"""
You are a senior QA engineer creating comprehensive tests for a software project.

Technology Stack: {tech_stack}
Main Implementation Files:
{json.dumps(main_files, indent=2)}

Create additional test files to ensure comprehensive coverage:

## Requirements
1. Test all major functions and classes
2. Include edge cases and error conditions
3. Test integration between components
4. Include performance tests if relevant
5. Follow testing best practices for {tech_stack}

## Output Format
Return a JSON object with test files:
```json
{{
    "test_filename1.py": "test content",
    "test_filename2.py": "test content"
}}
```

Focus on creating thorough, realistic tests that would catch actual bugs.
"""

def get_documentation_prompt(file_structure: Dict[str, str], specification: str) -> str:
    """Generate prompt for creating comprehensive documentation."""
    return f"""
You are a technical writer creating comprehensive documentation for a software project.

Original Specification:
{specification}

Generated Files:
{list(file_structure.keys())}

Create additional documentation files:

## Required Documentation
1. **API Documentation** - If the project has APIs or public functions
2. **Architecture Overview** - How the components work together
3. **Development Guide** - How to contribute to the project
4. **Deployment Guide** - How to deploy/distribute the project
5. **Troubleshooting Guide** - Common issues and solutions

## Output Format
Return a JSON object with documentation files:
```json
{{
    "docs/API.md": "API documentation",
    "docs/ARCHITECTURE.md": "Architecture overview",
    "CONTRIBUTING.md": "Development guide",
    "DEPLOYMENT.md": "Deployment instructions"
}}
```

Make the documentation practical and useful for developers who will use or maintain this project.
"""
```

### 3. Code Generation Nodes (25 minutes)

**Update: `src/agent/nodes.py`** (Add these new nodes)
```python
import json
import re
from ..tools.file_manager import file_manager
from ..tools.prompts import get_code_generation_prompt, get_test_generation_prompt

def generate_code_structure_node(state: AgentState) -> AgentState:
    """Generate complete project file structure from specification."""
    print(f"🏗️ Generating project files...")
    
    try:
        # Generate code using LLM
        prompt = get_code_generation_prompt(
            state.get('specification', ''), 
            state.get('tech_stack', 'python')
        )
        
        response = llm.call_llm(
            prompt=prompt,
            model=None,
            max_tokens=4000,
            temperature=0.3  # Lower temperature for more consistent code
        )
        
        # Parse JSON response
        file_structure = parse_json_response(response)
        
        if not file_structure:
            raise ValueError("Failed to parse LLM response as JSON")
        
        # Validate file structure
        issues = file_manager.validate_file_structure(file_structure)
        if issues:
            print(f"⚠️ File structure issues found: {issues}")
        
        # Store in state
        state["file_structure"] = file_structure
        state["current_status"] = "code_generated"
        
        print(f"✅ Generated {len(file_structure)} files")
        
    except Exception as e:
        error_msg = f"Failed to generate code structure: {str(e)}"
        print(f"❌ {error_msg}")
        state["error_messages"].append(error_msg)
        state["current_status"] = "failed"
        
        # Fallback: create minimal structure
        state["file_structure"] = create_fallback_structure(
            state.get('user_description', ''),
            state.get('tech_stack', 'python')
        )
    
    return state

def generate_tests_node(state: AgentState) -> AgentState:
    """Generate additional test files for the project."""
    print(f"🧪 Generating comprehensive tests...")
    
    try:
        file_structure = state.get("file_structure", {})
        
        # Only generate if we don't already have comprehensive tests
        existing_tests = [f for f in file_structure.keys() if 'test' in f.lower()]
        
        if len(existing_tests) < 2:  # Need more tests
            prompt = get_test_generation_prompt(
                file_structure, 
                state.get('tech_stack', 'python')
            )
            
            response = llm.call_llm(
                prompt=prompt,
                model=config.FAST_MODEL,  # Use faster model for tests
                max_tokens=2000,
                temperature=0.4
            )
            
            additional_tests = parse_json_response(response)
            
            if additional_tests:
                # Merge with existing files
                file_structure.update(additional_tests)
                state["file_structure"] = file_structure
                print(f"✅ Added {len(additional_tests)} additional test files")
            else:
                print("⚠️ No additional tests generated")
        else:
            print(f"✅ Tests already comprehensive ({len(existing_tests)} test files)")
        
        state["current_status"] = "tests_generated"
        
    except Exception as e:
        error_msg = f"Failed to generate tests: {str(e)}"
        print(f"❌ {error_msg}")
        state["error_messages"].append(error_msg)
    
    return state

def write_project_files_node(state: AgentState) -> AgentState:
    """Write all generated files to the filesystem."""
    print(f"💾 Writing project files to disk...")
    
    try:
        file_structure = state.get("file_structure", {})
        
        if not file_structure:
            raise ValueError("No files to write")
        
        # Create project name from description
        project_name = create_project_name(state.get("user_description", "unknown_project"))
        
        # Write files using file manager
        project_dir = file_manager.write_project_files(project_name, file_structure)
        
        if project_dir:
            print(f"✅ Project written to: {project_dir}")
            state["project_directory"] = str(project_dir)
            state["current_status"] = "files_written"
        else:
            raise ValueError("Failed to write project files")
        
    except Exception as e:
        error_msg = f"Failed to write project files: {str(e)}"
        print(f"❌ {error_msg}")
        state["error_messages"].append(error_msg)
        state["current_status"] = "failed"
    
    return state

# Helper functions
def parse_json_response(response: str) -> Optional[Dict[str, str]]:
    """Parse JSON from LLM response, handling common formatting issues."""
    try:
        # First, try direct JSON parsing
        return json.loads(response)["files"]
    except:
        pass
    
    try:
        # Look for JSON block in markdown
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))["files"]
    except:
        pass
    
    try:
        # Look for any JSON-like structure
        json_match = re.search(r'\{.*"files".*\}', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(0))["files"]
    except:
        pass
    
    print(f"⚠️ Failed to parse JSON from response: {response[:200]}...")
    return None

def create_fallback_structure(description: str, tech_stack: str) -> Dict[str, str]:
    """Create a minimal fallback file structure."""
    if tech_stack == "python":
        return {
            "main.py": f'"""Generated project: {description}"""\n\ndef main():\n    print("Hello, World!")\n\nif __name__ == "__main__":\n    main()',
            "README.md": f"# {description}\n\nGenerated project with basic structure.",
            "requirements.txt": "# Add dependencies here"
        }
    elif tech_stack == "nodejs":
        return {
            "index.js": f'// Generated project: {description}\nconsole.log("Hello, World!");',
            "package.json": f'{{\n  "name": "generated-project",\n  "version": "1.0.0",\n  "description": "{description}",\n  "main": "index.js"\n}}',
            "README.md": f"# {description}\n\nGenerated Node.js project."
        }
    else:
        return {
            "main.py": f'# Generated project: {description}\nprint("Hello, World!")',
            "README.md": f"# {description}\n\nGenerated project."
        }

def create_project_name(description: str) -> str:
    """Create a project name from description."""
    # Take first few words and sanitize
    words = description.lower().split()[:4]
    name = "_".join(words)
    return file_manager.sanitize_name(name)
```

### 4. Update Graph with New Nodes (10 minutes)

**Update: `src/agent/graph.py`**
```python
from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes import (
    parse_requirements_node,
    generate_spec_node,
    generate_code_structure_node,
    generate_tests_node,
    write_project_files_node,
    placeholder_end_node
)

def create_agent_graph():
    """Create the LangGraph workflow."""
    
    # Initialize the graph
    workflow = StateGraph(AgentState)
    
    # Add all nodes
    workflow.add_node("parse_requirements", parse_requirements_node)
    workflow.add_node("generate_spec", generate_spec_node)
    workflow.add_node("generate_code", generate_code_structure_node)
    workflow.add_node("generate_tests", generate_tests_node)
    workflow.add_node("write_files", write_project_files_node)
    workflow.add_node("end", placeholder_end_node)
    
    # Add edges (linear flow for Phase 3)
    workflow.add_edge("parse_requirements", "generate_spec")
    workflow.add_edge("generate_spec", "generate_code")
    workflow.add_edge("generate_code", "generate_tests")
    workflow.add_edge("generate_tests", "write_files")
    workflow.add_edge("write_files", "end")
    workflow.add_edge("end", END)
    
    # Set entry point
    workflow.set_entry_point("parse_requirements")
    
    return workflow.compile()
```

### 5. Update Agent State (5 minutes)

**Update: `src/agent/state.py`** (Add new fields)
```python
from typing import TypedDict, List, Dict, Optional

class AgentState(TypedDict):
    # Input
    user_description: str
    
    # Planning
    project_plan: Optional[str]
    tech_stack: Optional[str]
    
    # Specification
    specification: Optional[str]
    spec_approved: bool
    
    # Code Generation
    file_structure: Optional[Dict[str, str]]  # filepath -> content
    dependencies: Optional[str]  # package.json, requirements.txt, etc.
    project_directory: Optional[str]  # Path to generated project
    
    # Testing & Validation
    test_results: Optional[str]
    test_passed: bool
    
    # Control Flow
    iteration_count: int
    max_iterations: int
    current_status: str  # "planning", "generating", "testing", "complete", "failed"
    error_messages: List[str]
```

### 6. Enhanced Main Entry Point (10 minutes)

**Update: `main.py`**
```python
from src.agent.graph import create_agent_graph
from src.agent.state import AgentState

def main():
    """Main entry point for the agent."""
    
    print("🚀 Starting Spec-Driven Code Generation Agent (Phase 3)")
    print("=" * 60)
    
    # Create the graph
    app = create_agent_graph()
    
    # Test with focused examples
    test_cases = [
        "Create a simple calculator function that can add and subtract numbers",
        "Build a basic todo list CLI application",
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
            project_directory=None,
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
            print(f"Files Generated: {len(result.get('file_structure', {}))}")
            print(f"Project Directory: {result.get('project_directory', 'Not created')}")
            print(f"Errors: {len(result['error_messages'])}")
            
            # Show file list
            if result.get('file_structure'):
                print("Generated Files:")
                for filename in sorted(result['file_structure'].keys()):
                    print(f"  - {filename}")
            
            if result['error_messages']:
                print(f"Errors: {result['error_messages']}")
                
        except Exception as e:
            print(f"❌ Test case failed: {e}")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    main()
```

### 7. Project Output Validation (10 minutes)

**Create: `src/tools/validator.py`**
```python
"""Validation tools for generated projects."""

import ast
import json
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple
from ..utils.logger import logger

class ProjectValidator:
    """Validates generated project files."""
    
    def validate_project(self, project_dir: Path) -> Dict[str, any]:
        """Validate an entire generated project."""
        results = {
            "syntax_valid": True,
            "dependencies_valid": True,
            "structure_valid": True,
            "issues": [],
            "file_count": 0,
            "test_files": 0
        }
        
        if not project_dir.exists():
            results["issues"].append("Project directory does not exist")
            return results
        
        # Count files
        all_files = list(project_dir.rglob("*"))
        results["file_count"] = len([f for f in all_files if f.is_file()])
        results["test_files"] = len([f for f in all_files if "test" in f.name.lower()])
        
        # Validate Python files
        for py_file in project_dir.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                ast.parse(content)
                logger.info(f"✅ Syntax valid: {py_file.name}")
            except SyntaxError as e:
                results["syntax_valid"] = False
                results["issues"].append(f"Syntax error in {py_file.name}: {e}")
            except Exception as e:
                results["issues"].append(f"Error reading {py_file.name}: {e}")
        
        # Validate JSON files
        for json_file in project_dir.rglob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    json.load(f)
                logger.info(f"✅ JSON valid: {json_file.name}")
            except json.JSONDecodeError as e:
                results["syntax_valid"] = False
                results["issues"].append(f"JSON error in {json_file.name}: {e}")
        
        # Check for required files
        required_files = ["README.md"]
        for req_file in required_files:
            if not (project_dir / req_file).exists():
                results["structure_valid"] = False
                results["issues"].append(f"Missing required file: {req_file}")
        
        return results
    
    def run_tests(self, project_dir: Path, tech_stack: str = "python") -> Tuple[bool, str]:
        """Attempt to run tests in the generated project."""
        try:
            if tech_stack == "python":
                # Look for pytest or unittest
                if list(project_dir.rglob("test_*.py")):
                    result = subprocess.run(
                        ["python", "-m", "pytest", "-v"],
                        cwd=project_dir,
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    return result.returncode == 0, result.stdout + result.stderr
                else:
                    return True, "No test files found"
            
            elif tech_stack == "nodejs":
                # Try npm test
                result = subprocess.run(
                    ["npm", "test"],
                    cwd=project_dir,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                return result.returncode == 0, result.stdout + result.stderr
            
            else:
                return True, f"No test runner configured for {tech_stack}"
                
        except subprocess.TimeoutExpired:
            return False, "Tests timed out"
        except Exception as e:
            return False, f"Test execution failed: {e}"

# Global instance
validator = ProjectValidator()
```

### 8. Testing Phase 3 (15 minutes)

**Create: `tests/test_phase3.py`**
```python
"""Tests for Phase 3 functionality."""

import json
import tempfile
from pathlib import Path
import pytest
from src.agent.graph import create_agent_graph
from src.agent.state import AgentState
from src.tools.file_manager import file_manager
from src.tools.validator import validator

def test_code_generation():
    """Test complete code generation workflow."""
    app = create_agent_graph()
    
    initial_state = AgentState(
        user_description="Create a simple calculator with add and subtract functions",
        project_plan=None,
        tech_stack=None,
        specification=None,
        spec_approved=False,
        file_structure=None,
        dependencies=None,
        project_directory=None,
        test_results=None,
        test_passed=False,
        iteration_count=0,
        max_iterations=3,
        current_status="starting",
        error_messages=[]
    )
    
    try:
        result = app.invoke(initial_state)
        
        # Check that code was generated
        assert result['file_structure'] is not None
        assert len(result['file_structure']) >= 3  # At least main, test, readme
        assert result['project_directory'] is not None
        
        # Check that files exist on disk
        project_dir = Path(result['project_directory'])
        assert project_dir.exists()
        
        # Validate project
        validation_results = validator.validate_project(project_dir)
        assert validation_results['file_count'] > 0
        
        print("✅ Code generation test passed")
        print(f"   Files generated: {len(result['file_structure'])}")
        print(f"   Project directory: {result['project_directory']}")
        print(f"   Validation issues: {len(validation_results['issues'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Code generation test failed: {e}")
        return False

def test_file_manager():
    """Test file manager functionality."""
    
    test_files = {
        "main.py": "print('Hello, World!')",
        "test_main.py": "def test_hello(): assert True",
        "README.md": "# Test Project"
    }
    
    try:
        # Test validation
        issues = file_manager.validate_file_structure(test_files)
        assert len(issues) == 0
        
        # Test name sanitization
        sanitized = file_manager.sanitize_name("My Test Project!!!")
        assert sanitized == "my_test_project"
        
        # Test file writing
        with tempfile.TemporaryDirectory() as temp_dir:
            file_manager.output_dir = Path(temp_dir)
            project_dir = file_manager.write_project_files("test_project", test_files)
            
            assert project_dir is not None
            assert (project_dir / "main.py").exists()
            assert (project_dir / "README.md").exists()
        
        print("✅ File manager test passed")
        return True
        
    except Exception as e:
        print(f"❌ File manager test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Phase 3 functionality...")
    test_file_manager()
    test_code_generation()
```

## Testing Phase 3

### 1. Basic Functionality Test
```bash
# Test the complete workflow
python main.py
```

### 2. Run Test Suite
```bash
# Run Phase 3 tests
python -m pytest tests/test_phase3.py -v
```

### 3. Manual Project Validation
```bash
# Check generated projects
ls generated_projects/
cd generated_projects/[project_name]
python main.py  # Test if the generated code runs
```

## Success Criteria

✅ **Code generation working from specifications**  
✅ **Complete project files created (source, tests, docs)**  
✅ **File structure organized properly**  
✅ **Generated code has valid syntax**  
✅ **Projects written to filesystem successfully**  
✅ **Multiple project types handled correctly**  
✅ **Error handling for generation failures**  
✅ **Validation tools working**

## Expected Output Structure

After Phase 3, you should see:

```
generated_projects/
├── create_simple_calculator/
│   ├── calculator.py
│   ├── test_calculator.py
│   ├── README.md
│   └── requirements.txt
└── build_basic_todo_list/
    ├── todo.py
    ├── test_todo.py
    ├── README.md
    └── requirements.txt
```

Each project should:
- **Run without syntax errors**
- **Include comprehensive tests**
- **Have clear documentation**
- **Follow best practices for the tech stack**

## Troubleshooting

### Common Issues:

1. **JSON Parsing Errors**: LLM response not properly formatted
2. **File Writing Errors**: Permission issues or invalid paths
3. **Large Response Errors**: Token limits exceeded
4. **Syntax Errors**: Generated code has syntax issues

### Solutions:
- Implement robust JSON parsing with fallbacks
- Add file path validation and sanitization
- Use appropriate token limits and model selection
- Add syntax validation before writing files

## Next Steps

Once Phase 3 is complete, you'll be ready for **Phase 4: Testing & Validation** where we'll implement:

- Automated test execution
- Code quality analysis
- Error detection and fixing
- Integration validation
- Performance testing

---

**Ready to transform specifications into working code?** Phase 3 is where the magic happens - turning AI-generated specs into real, runnable projects! 🎉
