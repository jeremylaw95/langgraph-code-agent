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