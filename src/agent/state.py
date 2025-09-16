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
    
    # Code Generation
    file_structure: Optional[Dict[str, str]]  # filepath -> content
    current_status: str  # "planning", "generating", "testing", "complete", "failed"
    error_messages: List[str]