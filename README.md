# Agentic Spec-to-Code Exercise - Jeremy Law

A Python agent that generates complete software packages from plain-language descriptions using LLM-powered spec-driven development.

## 🚀 Quick Start

**Prerequisites:** Python 3.9+, Tessl API token

1. **Setup:**
   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate
   # macOS/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure `.env` file:**
   ```bash
   # Create .env file with your API token:
   OPENAI_API_KEY=your_tessl_token_here
   ANTHROPIC_API_KEY=your_tessl_token_here
   ```

3. **Run:**
   ```bash
   python main.py
   ```

Generated projects appear in `generated_projects/`. Run tests with `python -m pytest tests/ -v`.

## 🎯 Design Decisions

**Architecture: LangGraph** - Chosen for typed state management, node-based workflows, and built-in error handling.

**Core Tools:**
- **LLM Interface**: Unified API for OpenAI/Anthropic models with automatic routing
- **Prompt System**: Structured templates with JSON-enforced output formatting  
- **File Manager**: Safe file operations with validation and sanitization
- **Robust Parsing**: 4-tier fallback strategy for handling malformed LLM responses

**Spec-Driven Pipeline:**
Requirements Analysis → Specification Generation → Code Generation → Testing → File Writing

This ensures all code is generated **from** specifications, not ad-hoc.

## 🔧 Development Methodology

**LLM-Assisted Development**: Used Claude Sonnet 4 for design, code review, and debugging. Most effective with specific context and clear constraints rather than open-ended requests.

**5-Phase Iterative Process**: Foundation → Core Nodes → Code Generation → Error Handling → Testing. Each phase tested with real examples before proceeding.

## 🔍 Key Observations

**Prompt Patterns:**
- JSON enforcement vs. markdown: Almost completely eradicated parsing errors
- Temperature optimization: 0.3 for code, 0.4 for creative tasks
- Multi-stage prompting outperforms single large prompts

**Failure Modes:**
- JSON parsing failures: Solved with fallback strategy
- Code truncation: Balanced prompt detail vs. token limits
- Tech stack mismatches: Added validation between planning and implementation
- Complex inputs likely to generate incomplete code

**Success Patterns:**
- Specification quality directly correlates with code quality
- Fallback strategies essential
- Incremental complexity builds system confidence

## 🤔 Reflection

**What would I do differently?**
1. Start with error handling and observability from day one
2. Implement validation checks between workflow stages earlier  
3. Design modular, composable prompt templates
4. Write simple unit tests earlier and iterate

**How would I improve the solution?**
- **Short-term**: Interactive spec review, code quality checks, better templates
- **Medium-term**: Test execution feedback loops, multi-language support, version control
- **Long-term**: Learning system, multi-agent collaboration, production deployment

**With one more hour?**
1. Interactive specification review 
2. Actual generated project test execution 
3. Better project templates 
4. Enhanced error reporting 