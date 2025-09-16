# AgentState definition - placeholder for Phase 1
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
    
    # Testing & Validation
    test_results: Optional[str]
    test_passed: bool
    
    # Control Flow
    iteration_count: int
    max_iterations: int
    current_status: str  # "planning", "generating", "testing", "complete", "failed"
    error_messages: List[str]