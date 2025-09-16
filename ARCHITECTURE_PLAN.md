# LangGraph Agent Architecture Plan

## Overview
This document outlines the architecture for a spec-driven code generation agent using LangGraph.

## State Schema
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
    
    # Testing & Validation
    test_results: Optional[str]
    test_passed: bool
    
    # Control Flow
    iteration_count: int
    max_iterations: int
    current_status: str  # "planning", "generating", "testing", "complete", "failed"
    error_messages: List[str]
```

## Node Definitions

### 1. Parse Requirements Node
- **Input**: user_description
- **Output**: project_plan, tech_stack
- **LLM Task**: Analyze requirements, choose appropriate technology stack

### 2. Generate Specification Node  
- **Input**: user_description, project_plan, tech_stack
- **Output**: specification
- **LLM Task**: Create detailed technical specification in markdown format

### 3. Review Specification Node
- **Input**: specification, user_description
- **Output**: spec_approved (boolean)
- **LLM Task**: Validate spec completeness and alignment with requirements

### 4. Generate Code Structure Node
- **Input**: specification, tech_stack
- **Output**: file_structure, dependencies
- **LLM Task**: Create all necessary files (source, tests, config)

### 5. Run Tests Node
- **Input**: file_structure, dependencies, tech_stack
- **Output**: test_results, test_passed
- **Tool Task**: Execute tests and capture results

### 6. Fix Issues Node
- **Input**: file_structure, test_results, specification
- **Output**: file_structure (updated)
- **LLM Task**: Fix failing tests and code issues

### 7. Final Review Node
- **Input**: All state
- **Output**: current_status
- **LLM Task**: Validate completion and quality

## Edge Conditions

### Conditional Edges
1. **After Review Specification**: 
   - If `spec_approved == True` → Generate Code Structure
   - If `spec_approved == False` → Generate Specification (retry)

2. **After Run Tests**:
   - If `test_passed == True` → Final Review
   - If `test_passed == False AND iteration_count < max_iterations` → Fix Issues
   - If `test_passed == False AND iteration_count >= max_iterations` → Final Review (failed)

3. **After Fix Issues**:
   - → Run Tests (retry loop)

### Error Handling
- Each node should catch exceptions and add to `error_messages`
- If critical errors occur, set `current_status = "failed"`
- Implement maximum iteration limits to prevent infinite loops
