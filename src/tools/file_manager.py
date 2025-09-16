# File operations - placeholder for Phase 1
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
    
    def clean_output_directory(self) -> bool:
        """Clean the entire output directory of all generated projects."""
        try:
            import shutil
            if self.output_dir.exists():
                # Remove all contents but keep the directory
                for item in self.output_dir.iterdir():
                    if item.is_dir():
                        shutil.rmtree(item)
                        logger.info(f"Removed directory: {item}")
                    else:
                        item.unlink()
                        logger.info(f"Removed file: {item}")
                logger.info(f"Cleaned output directory: {self.output_dir}")
                return True
            return True
        except Exception as e:
            logger.error(f"Failed to clean output directory: {e}")
            return False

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