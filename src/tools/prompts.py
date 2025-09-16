"""Prompt templates for different agent tasks."""

def get_requirements_analysis_prompt(user_description: str) -> str:
    """Generate prompt for analyzing user requirements."""
    return f"""
You are a senior software architect. Analyze the following project description and provide a structured analysis.

Project Description: "{user_description}"

Please provide your analysis in the following format:

## Project Analysis
- **Complexity Level**: [Simple/Medium/Complex]
- **Primary Domain**: [Web App/CLI Tool/Library/API/etc.]
- **Key Features**: [List 3-5 main features]

## Technology Recommendations
- **Recommended Tech Stack**: [Python/Node.js/Go/etc.]
- **Framework**: [Flask/FastAPI/Express/etc. or "None" for simple scripts]
- **Database**: [SQLite/PostgreSQL/None/etc.]
- **Testing Framework**: [pytest/jest/etc.]

## Project Structure
- **Estimated Files**: [3-5/6-10/10+]
- **Main Components**: [List key modules/components]
- **Dependencies**: [List 3-5 key dependencies]

## Implementation Plan
- **Phase 1**: [Core functionality]
- **Phase 2**: [Additional features]
- **Phase 3**: [Testing and documentation]

Keep your response concise and practical. Focus on actionable recommendations.
"""

def get_specification_prompt(user_description: str, analysis: str) -> str:
    """Generate prompt for creating technical specification."""
    return f"""
You are a technical lead creating a detailed specification document. Based on the project description and analysis, create a comprehensive technical specification.

Project Description: "{user_description}"

Analysis:
{analysis}

Create a detailed technical specification in Markdown format with the following sections:

# Technical Specification

## 1. Project Overview
- Brief description and goals
- Target audience/use case

## 2. Technical Architecture
- Tech stack details
- System architecture overview
- Key design patterns

## 3. File Structure
project/
├── [detailed file structure]
```

## 4. Core Components
### Component 1: [Name]
- **Purpose**: [What it does]
- **Key Functions**: [List main functions/methods]
- **Input/Output**: [Data flow]

### Component 2: [Name]
[Similar structure]

## 5. Data Models
- Define key data structures
- Input/output formats
- Configuration requirements

## 6. API/Interface Design
- Function signatures
- Input/output specifications
- Error handling approach

## 7. Dependencies
- Required packages with versions
- External services/APIs
- Development dependencies

## 8. Testing Strategy
- Unit test approach
- Integration test plan
- Test data requirements

## 9. Implementation Order
1. [First priority items]
2. [Second priority items]
3. [Final touches]

Make the specification detailed enough that a developer could implement the project without additional clarification.
"""

def get_review_prompt(specification: str, user_description: str) -> str:
    """Generate prompt for reviewing specification quality."""
    return f"""
You are a senior technical reviewer. Review the following technical specification for completeness and quality.

Original Request: "{user_description}"

Technical Specification:
{specification}

Evaluate the specification on these criteria:

## Review Checklist
1. **Completeness**: Does it cover all aspects of the original request?
2. **Clarity**: Is it clear and unambiguous?
3. **Technical Accuracy**: Are the technical choices appropriate?
4. **Implementability**: Can a developer follow this to build the project?
5. **Testing Coverage**: Is the testing approach adequate?

## Review Result
Rate the specification: [APPROVED/NEEDS_REVISION]

## Issues Found (if any)
- [List any problems or gaps]

## Recommendations
- [Suggest improvements]

## Verdict
[Provide final recommendation: APPROVED or NEEDS_REVISION with reasons]

Be thorough but fair in your review. Only approve specifications that are truly ready for implementation.
"""

def get_code_generation_prompt(specification: str, tech_stack: str) -> str:
    """Generate prompt for creating project files from specification."""
    return f"""
You are a senior software engineer implementing a project from a technical specification. Generate ALL necessary files for a complete, working project.

Technical Specification:
{specification}

Technology Stack: {tech_stack}

Generate a complete project with the following requirements:

## Output Format
Provide your response as a JSON object with this exact structure. CRITICAL: Ensure all file content is properly escaped for JSON:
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

**JSON Formatting Requirements:**
- Use double quotes for all strings
- Escape quotes within file content using backslash-quote
- Replace actual newlines with backslash-n
- Do NOT use triple quotes - use escaped quotes instead
- Ensure the JSON is valid and can be parsed by json.loads()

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

def get_test_generation_prompt(file_structure: dict, tech_stack: str) -> str:
    """Generate prompt for creating additional tests."""
    import json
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

def get_documentation_prompt(file_structure: dict, specification: str) -> str:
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

