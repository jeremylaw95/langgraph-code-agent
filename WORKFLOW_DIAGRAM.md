# LangGraph Workflow Diagram

## Visual Flow
```
┌─────────────────┐
│  User Input     │
│  (Description)  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Parse           │
│ Requirements    │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Generate        │
│ Specification   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐    NO   ┌─────────────────┐
│ Review          │◄────────┤ Spec Approved?  │
│ Specification   │         └─────────────────┘
└─────────┬───────┘                │
          │                        │ YES
          ▼                        ▼
┌─────────────────┐         ┌─────────────────┐
│ Generate Code   │         │ Generate File   │
│ Structure       │◄────────┤ Structure       │
└─────────┬───────┘         └─────────────────┘
          │
          ▼
┌─────────────────┐
│ Run Tests       │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐    NO   ┌─────────────────┐
│ Tests Passed?   │─────────┤ Max Iterations? │
└─────────┬───────┘         └─────────┬───────┘
          │ YES                       │ NO
          ▼                           ▼
┌─────────────────┐              ┌─────────────────┐
│ Final Review    │              │ Fix Issues      │
└─────────┬───────┘              └─────────┬───────┘
          │                                │
          ▼                                │
┌─────────────────┐                        │
│ Complete/Failed │                        │
└─────────────────┘                        │
                                           │
          ┌────────────────────────────────┘
          │
          ▼
    ┌─────────────────┐
    │ Run Tests       │
    │ (Retry)         │
    └─────────────────┘
```

## Node Responsibilities Detail

### 🔍 Parse Requirements
- **Input**: Raw user description
- **Process**: 
  - Analyze requirements using LLM
  - Determine appropriate tech stack
  - Identify project scope and complexity
- **Output**: Structured project plan and tech stack choice

### 📋 Generate Specification  
- **Input**: User description + project plan
- **Process**:
  - Create detailed technical specification
  - Define API interfaces, data structures
  - Specify file organization and dependencies
- **Output**: Comprehensive markdown specification

### ✅ Review Specification
- **Input**: Generated specification + original requirements
- **Process**:
  - Validate spec completeness
  - Check alignment with original requirements
  - Identify missing components
- **Output**: Boolean approval + feedback for improvements

### 🏗️ Generate File Structure
- **Input**: Approved specification + tech stack
- **Process**:
  - Create all source code files
  - Generate package management files
  - Create comprehensive tests
  - Generate documentation
- **Output**: Complete project file structure

### 🧪 Run Tests
- **Input**: Generated code + tests
- **Process**:
  - Execute language-specific test runner
  - Capture test results and error messages
  - Parse output for success/failure status
- **Output**: Test results + pass/fail status

### 🔧 Fix Issues
- **Input**: Failed tests + error messages + specification
- **Process**:
  - Analyze failure reasons
  - Generate targeted fixes
  - Preserve specification compliance
- **Output**: Updated code files

### 🎯 Final Review
- **Input**: Complete project state
- **Process**:
  - Validate all requirements met
  - Check code quality and completeness
  - Verify test coverage
- **Output**: Final success/failure status

## Error Handling Strategy

### Retry Logic
- **Specification**: Up to 2 retries for spec approval
- **Code Generation**: Up to 3 iterations for test fixes
- **Critical Failures**: Immediate termination with clear error message

### Graceful Degradation
- If tests can't run → Generate code anyway with warning
- If formatting fails → Provide unformatted but functional code
- If dependencies can't be resolved → Provide manual installation instructions

## State Transitions

### Success Path
`Input → Plan → Spec → Approve → Code → Tests → Pass → Complete`

### Retry Paths
- **Spec Rejection**: `Spec → Review → (Retry) → Spec`
- **Test Failures**: `Tests → Fix → Tests → (Repeat until pass or max iterations)`

### Failure Scenarios
- **Invalid Input**: Early termination with guidance
- **LLM Errors**: Retry with exponential backoff
- **Max Iterations**: Graceful completion with partial results
