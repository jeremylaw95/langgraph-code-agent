"""Unit tests for the project validator module."""

import json
import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch, Mock
from src.tools.validator import ProjectValidator, validator


class TestProjectValidator:
    """Test suite for ProjectValidator class."""
    
    def setup_method(self):
        """Set up test environment before each test."""
        self.validator = ProjectValidator()
    
    def create_temp_project(self, files_dict):
        """Helper method to create temporary project with given files."""
        temp_dir = tempfile.mkdtemp()
        project_path = Path(temp_dir)
        
        for filepath, content in files_dict.items():
            file_path = project_path / filepath
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            if content is not None:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
            else:
                file_path.touch()
        
        return project_path
    
    def test_validator_initialization(self):
        """Test ProjectValidator initialization and global instance."""
        assert hasattr(self.validator, 'validate_project')
        assert hasattr(self.validator, 'run_tests')
        assert isinstance(validator, ProjectValidator)
    
    def test_validate_project_nonexistent_directory(self):
        """Test validation of non-existent project directory."""
        non_existent_path = Path("/this/path/does/not/exist")
        result = self.validator.validate_project(non_existent_path)
        
        assert result["syntax_valid"] is True
        assert result["structure_valid"] is True
        assert len(result["issues"]) == 1
        assert "Project directory does not exist" in result["issues"][0]
        assert result["file_count"] == 0
    
    def test_validate_project_valid_python_files(self):
        """Test validation of project with valid Python files."""
        files = {
            "README.md": "# Test Project",
            "main.py": "def main():\n    print('Hello, World!')",
            "test_main.py": "def test_main(): assert True"
        }
        
        project_path = self.create_temp_project(files)
        result = self.validator.validate_project(project_path)
        
        assert result["syntax_valid"] is True
        assert result["structure_valid"] is True
        assert result["file_count"] == 3
        assert result["test_files"] >= 1
        assert len(result["issues"]) == 0
    
    def test_validate_project_invalid_python_syntax(self):
        """Test validation of project with Python syntax errors."""
        files = {
            "README.md": "# Test Project",
            "main.py": "def main(\n    print('Missing closing parenthesis'",
            "good_file.py": "def good_function():\n    return True"
        }
        
        project_path = self.create_temp_project(files)
        result = self.validator.validate_project(project_path)
        
        assert result["syntax_valid"] is False
        assert result["structure_valid"] is True
        assert any("Syntax error in main.py" in issue for issue in result["issues"])
    
    def test_validate_project_invalid_json_files(self):
        """Test validation of project with invalid JSON files."""
        files = {
            "README.md": "# Test Project",
            "bad_config.json": "{ invalid json: missing quotes }"
        }
        
        project_path = self.create_temp_project(files)
        result = self.validator.validate_project(project_path)
        
        assert result["syntax_valid"] is False
        assert any("JSON error in bad_config.json" in issue for issue in result["issues"])
    
    @patch('subprocess.run')
    def test_run_tests_python_with_pytest(self, mock_subprocess):
        """Test running Python tests with pytest."""
        mock_result = Mock()
        mock_result.returncode = 0
        mock_result.stdout = "test_main.py::test_function PASSED"
        mock_result.stderr = ""
        mock_subprocess.return_value = mock_result
        
        files = {
            "README.md": "# Test Project",
            "test_main.py": "def test_function(): assert True"
        }
        
        project_path = self.create_temp_project(files)
        success, output = self.validator.run_tests(project_path, "python")
        
        assert success is True
        assert "PASSED" in output
        mock_subprocess.assert_called_once()
    
    @patch('subprocess.run')
    def test_run_tests_python_failed_tests(self, mock_subprocess):
        """Test running Python tests that fail."""
        mock_result = Mock()
        mock_result.returncode = 1
        mock_result.stdout = ""
        mock_result.stderr = "test_main.py::test_function FAILED"
        mock_subprocess.return_value = mock_result
        
        files = {
            "README.md": "# Test Project",
            "test_main.py": "def test_function(): assert False"
        }
        
        project_path = self.create_temp_project(files)
        success, output = self.validator.run_tests(project_path, "python")
        
        assert success is False
        assert "FAILED" in output
    
    def test_run_tests_python_no_test_files(self):
        """Test running tests when no test files exist."""
        files = {
            "README.md": "# Test Project",
            "main.py": "def main(): pass"
        }
        
        project_path = self.create_temp_project(files)
        success, output = self.validator.run_tests(project_path, "python")
        
        assert success is True
        assert output == "No test files found"
    
    def test_run_tests_unsupported_tech_stack(self):
        """Test running tests with unsupported tech stack."""
        files = {"README.md": "# Test Project"}
        
        project_path = self.create_temp_project(files)
        success, output = self.validator.run_tests(project_path, "unsupported_language")
        
        assert success is True
        assert "No test runner configured for unsupported_language" in output


if __name__ == "__main__":
    pytest.main([__file__, "-v"])