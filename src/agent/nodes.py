import json
import re
from typing import Optional, Dict
from .state import AgentState
from ..tools.llm_interface import llm
from ..tools.prompts import get_requirements_analysis_prompt
from ..tools.file_manager import file_manager
from ..tools.prompts import get_code_generation_prompt, get_test_generation_prompt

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
        
        print(f"🔍 DEBUG: LLM response received")
        print(f"🔍 DEBUG: Response length: {len(response)} characters")
        print(f"🔍 DEBUG: Max tokens requested: 4000")
        print(f"🔍 DEBUG: Response truncated: {'...' in response[-50:]}")
        
        # Parse JSON response
        file_structure = parse_json_response(response)
        
        if not file_structure:
            print("⚠️ JSON parsing failed, attempting manual extraction...")
            file_structure = extract_files_from_response(response, state.get('tech_stack', 'python'))
            
        if not file_structure:
            print("❌ All parsing methods failed, using fallback structure")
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
    
    # Debug config import
    try:
        from ..utils.config import config
        print(f"✅ DEBUG: Config imported successfully, FAST_MODEL: {config.FAST_MODEL}")
        fast_model = config.FAST_MODEL
    except Exception as e:
        print(f"❌ DEBUG: Config import failed: {e}")
        print(f"🔍 DEBUG: Using default model instead")
        fast_model = None  # Will use default model
    
    try:
        file_structure = state.get("file_structure", {})
        print(f"🔍 DEBUG: Current file structure has {len(file_structure)} files")
        
        # Only generate if we don't already have comprehensive tests
        existing_tests = [f for f in file_structure.keys() if 'test' in f.lower()]
        print(f"🔍 DEBUG: Found {len(existing_tests)} existing test files: {existing_tests}")
        
        if len(existing_tests) < 2:  # Need more tests
            prompt = get_test_generation_prompt(
                file_structure, 
                state.get('tech_stack', 'python')
            )
            
            response = llm.call_llm(
                prompt=prompt,
                model=fast_model,  # Use faster model for tests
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
        print(f"🔍 DEBUG: File structure to write: {len(file_structure)} files")
        print(f"🔍 DEBUG: Files: {list(file_structure.keys())}")
        
        if not file_structure:
            raise ValueError("No files to write")
        
        # Create project name from description
        project_name = create_project_name(state.get("user_description", "unknown_project"))
        print(f"🔍 DEBUG: Project name: '{project_name}'")
        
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
    print(f"🔍 DEBUG: Response length: {len(response)} characters")
    print(f"🔍 DEBUG: Response starts with: {response[:100]}...")
    print(f"🔍 DEBUG: Response ends with: ...{response[-100:]}")
    
    try:
        # First, try direct JSON parsing
        result = json.loads(response)["files"]
        print(f"✅ DEBUG: Direct JSON parsing successful, {len(result)} files found")
        return result
    except Exception as e:
        print(f"⚠️ DEBUG: Direct JSON parsing failed: {e}")
    
    try:
        # Look for JSON block in markdown
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response, re.DOTALL)
        if json_match:
            json_content = json_match.group(1)
            print(f"🔍 DEBUG: Found JSON in markdown block, length: {len(json_content)}")
            result = json.loads(json_content)["files"]
            print(f"✅ DEBUG: Markdown JSON parsing successful, {len(result)} files found")
            return result
    except Exception as e:
        print(f"⚠️ DEBUG: Markdown JSON parsing failed: {e}")
    
    try:
        # Try to extract and fix common JSON issues
        json_content = extract_and_fix_json(response)
        if json_content:
            result = json.loads(json_content)["files"]
            print(f"✅ DEBUG: Fixed JSON parsing successful, {len(result)} files found")
            return result
    except Exception as e:
        print(f"⚠️ DEBUG: Fixed JSON parsing failed: {e}")
    
    try:
        # Look for any JSON-like structure
        json_match = re.search(r'\{.*"files".*\}', response, re.DOTALL)
        if json_match:
            json_content = json_match.group(0)
            print(f"🔍 DEBUG: Found JSON-like structure, length: {len(json_content)}")
            print(f"🔍 DEBUG: JSON content preview: {json_content[:200]}...")
            result = json.loads(json_content)["files"]
            print(f"✅ DEBUG: Pattern JSON parsing successful, {len(result)} files found")
            return result
    except Exception as e:
        print(f"⚠️ DEBUG: Pattern JSON parsing failed: {e}")
    
    print(f"❌ DEBUG: All JSON parsing methods failed")
    print(f"⚠️ Failed to parse JSON from response: {response[:200]}...")
    return None

def extract_and_fix_json(response: str) -> Optional[str]:
    """Extract JSON from response and fix common formatting issues."""
    try:
        # Look for JSON block in markdown first
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response, re.DOTALL)
        if not json_match:
            # Look for any JSON-like structure
            json_match = re.search(r'\{.*"files".*\}', response, re.DOTALL)
        
        if not json_match:
            return None
            
        json_content = json_match.group(1) if json_match.groups() else json_match.group(0)
        
        # Fix common issues
        # Replace triple quotes with escaped quotes
        json_content = re.sub(r'"""([^"]*?)"""', lambda m: f'"{m.group(1).replace(chr(10), "\\n").replace(chr(13), "").replace('"', '\\"')}"', json_content)
        
        # Escape unescaped quotes within string values
        json_content = re.sub(r': "([^"]*)"([^,}\]]*)"([^"]*)"', r': "\1\"\2\"\3"', json_content)
        
        # Fix newlines within string values
        lines = json_content.split('\n')
        fixed_lines = []
        in_string = False
        for line in lines:
            if not in_string:
                # Check if we're starting a string value
                if ': "' in line and not line.strip().endswith('",') and not line.strip().endswith('"'):
                    in_string = True
                    fixed_lines.append(line.replace('\n', '\\n'))
                else:
                    fixed_lines.append(line)
            else:
                # We're inside a string value
                if line.strip().endswith('",') or line.strip().endswith('"'):
                    in_string = False
                    fixed_lines[-1] += '\\n' + line.replace('\n', '\\n')
                else:
                    fixed_lines[-1] += '\\n' + line.replace('\n', '\\n')
        
        return '\n'.join(fixed_lines)
        
    except Exception as e:
        print(f"❌ DEBUG: JSON extraction/fixing failed: {e}")
        return None

def extract_files_from_response(response: str, tech_stack: str) -> Optional[Dict[str, str]]:
    """Manually extract file content from response when JSON parsing fails."""
    print("🔍 DEBUG: Attempting manual file extraction...")
    files = {}
    
    try:
        # Look for common file patterns
        file_patterns = [
            r'([a-zA-Z0-9_/]+\.py).*?:\s*["\']([^"\']*)["\']',  # Python files
            r'([a-zA-Z0-9_/]+\.js).*?:\s*["\']([^"\']*)["\']',   # JavaScript files
            r'([a-zA-Z0-9_/]+\.md).*?:\s*["\']([^"\']*)["\']',   # Markdown files
            r'([a-zA-Z0-9_/]+\.txt).*?:\s*["\']([^"\']*)["\']',  # Text files
        ]
        
        for pattern in file_patterns:
            matches = re.findall(pattern, response, re.DOTALL)
            for filename, content in matches:
                files[filename] = content.strip()
        
        # If we found some files, return them
        if files:
            print(f"✅ DEBUG: Manual extraction found {len(files)} files")
            return files
            
        # Otherwise, try to create basic structure from response content
        if "calculator" in response.lower():
            files["main.py"] = create_basic_calculator_code()
            files["README.md"] = f"# Calculator Project\n\nGenerated from: {response[:200]}..."
            files["requirements.txt"] = "# No external dependencies"
            print(f"✅ DEBUG: Created basic calculator structure with {len(files)} files")
            return files
            
    except Exception as e:
        print(f"❌ DEBUG: Manual extraction failed: {e}")
    
    return None

def create_basic_calculator_code() -> str:
    """Create basic calculator code when parsing fails."""
    return '''def add(a, b):
    """Add two numbers."""
    return a + b

def subtract(a, b):
    """Subtract two numbers."""
    return a - b

def main():
    """Main function to demonstrate calculator."""
    print("Simple Calculator")
    print(f"5 + 3 = {add(5, 3)}")
    print(f"5 - 3 = {subtract(5, 3)}")

if __name__ == "__main__":
    main()'''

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


def placeholder_end_node(state: AgentState) -> AgentState:
    """Placeholder end node for Phase 2."""
    print("🎉 Phase 2 Complete!")
    state["current_status"] = "phase2_complete"
    return state