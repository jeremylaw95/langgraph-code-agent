"""Unit tests for the file manager module."""

import tempfile
import pytest
from pathlib import Path
from unittest.mock import patch
from src.tools.file_manager import FileManager, file_manager


class TestFileManager:
    """Test suite for FileManager class."""
    
    def test_file_manager_initialization(self):
        """Test FileManager initialization."""
        fm = FileManager("test_output")
        assert fm.output_dir == Path("test_output")
        assert fm.output_dir.exists()
    
    def test_global_file_manager_instance(self):
        """Test that global file_manager instance is available."""
        assert isinstance(file_manager, FileManager)
        assert hasattr(file_manager, 'create_project_directory')
        assert hasattr(file_manager, 'write_file')
        assert hasattr(file_manager, 'validate_file_structure')
    
    def test_sanitize_name_basic(self):
        """Test basic name sanitization."""
        assert FileManager.sanitize_name("My Test Project!!!") == "my_test_project"
        assert FileManager.sanitize_name("Simple Name") == "simple_name"
        assert FileManager.sanitize_name("project-name") == "project-name"
        assert FileManager.sanitize_name("project_name") == "project_name"
    
    def test_sanitize_name_edge_cases(self):
        """Test edge cases in name sanitization."""
        assert FileManager.sanitize_name("!!!@#$%^&*()") == ""
        assert FileManager.sanitize_name("   spaces   ") == "spaces"
        assert FileManager.sanitize_name("multiple___underscores") == "multiple_underscores"
        assert FileManager.sanitize_name("Special@Chars#Here") == "special_chars_here"
    
    def test_validate_file_structure_valid(self):
        """Test validation of valid file structure."""
        files = {
            "main.py": "print('Hello, World!')",
            "test_main.py": "def test_hello(): assert True",
            "README.md": "# Test Project",
            "__init__.py": ""  # Empty __init__.py should be allowed
        }
        
        issues = file_manager.validate_file_structure(files)
        assert len(issues) == 0
    
    def test_validate_file_structure_empty_files(self):
        """Test validation catches empty files (except __init__.py)."""
        files = {
            "main.py": "",  # Empty file should be flagged
            "test_main.py": "   ",  # Whitespace-only should be flagged
            "__init__.py": "",  # Empty __init__.py should be allowed
            "README.md": "# Valid content"
        }
        
        issues = file_manager.validate_file_structure(files)
        assert len(issues) == 2
        assert any("Empty file: main.py" in issue for issue in issues)
        assert any("Empty file: test_main.py" in issue for issue in issues)
        assert not any("__init__.py" in issue for issue in issues)
    
    def test_validate_file_structure_invalid_paths(self):
        """Test validation catches invalid file paths."""
        files = {
            "../escape.py": "print('escape attempt')",
            "/absolute/path.py": "print('absolute path')",
            "normal/file.py": "print('normal')",
            "valid.py": "print('valid')"
        }
        
        issues = file_manager.validate_file_structure(files)
        assert len(issues) >= 2
        assert any("Invalid file path: ../escape.py" in issue for issue in issues)
        assert any("Invalid file path: /absolute/path.py" in issue for issue in issues)
    
    def test_create_project_directory(self):
        """Test project directory creation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            fm = FileManager(temp_dir)
            project_dir = fm.create_project_directory("Test Project!!!")
            
            expected_path = Path(temp_dir) / "test_project"
            assert project_dir == expected_path
            assert project_dir.exists()
            assert project_dir.is_dir()
    
    def test_write_file_simple(self):
        """Test writing a simple file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir)
            fm = FileManager()
            
            success = fm.write_file(project_dir, "test.py", "print('hello')")
            assert success is True
            
            file_path = project_dir / "test.py"
            assert file_path.exists()
            with open(file_path, 'r') as f:
                assert f.read() == "print('hello')"
    
    def test_write_file_with_subdirectories(self):
        """Test writing files with subdirectory creation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_dir = Path(temp_dir)
            fm = FileManager()
            
            success = fm.write_file(project_dir, "src/utils/helper.py", "def help(): pass")
            assert success is True
            
            file_path = project_dir / "src" / "utils" / "helper.py"
            assert file_path.exists()
            assert (project_dir / "src").exists()
            assert (project_dir / "src" / "utils").exists()
    
    def test_write_project_files_success(self):
        """Test writing complete project files."""
        test_files = {
            "main.py": "print('Hello, World!')",
            "test_main.py": "def test_hello(): assert True",
            "README.md": "# Test Project",
            "src/utils.py": "def utility(): pass"
        }
        
        with tempfile.TemporaryDirectory() as temp_dir:
            fm = FileManager(temp_dir)
            project_dir = fm.write_project_files("test_project", test_files)
            
            assert project_dir is not None
            assert project_dir.exists()
            
            # Check all files were created
            for filepath in test_files.keys():
                file_path = project_dir / filepath
                assert file_path.exists(), f"File {filepath} was not created"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])