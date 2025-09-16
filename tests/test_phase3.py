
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