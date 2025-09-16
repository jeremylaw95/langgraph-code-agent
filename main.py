from src.agent.graph import create_agent_graph
from src.agent.state import AgentState
from src.tools.file_manager import file_manager

def main():
    """Main entry point for the agent."""
    
    print("🚀 Starting Spec-Driven Code Generation Agent (Phase 3)")
    print("=" * 60)
    
    # Clean previous generated projects to ensure fresh runs
    print("🧹 Cleaning previous generated projects...")
    if file_manager.clean_output_directory():
        print("✅ Previous projects cleaned successfully")
    else:
        print("⚠️ Warning: Could not clean all previous projects")
    
    # Create the graph
    app = create_agent_graph()
    
    # Test with focused examples
    test_cases = [
        "Create a simple calculator function that can add and subtract numbers",
        "Build a basic todo list application",
        "Create a text processing utility that reads files, counts word frequencies, and generates reports. The program should accept a directory path, process all .txt files, and output statistics including total words, unique words, most frequent words, and save results to a CSV file.",
        "Build a program that fetches data from a public REST API (like JSONPlaceholder or a weather API), processes the JSON responses, and generates summary reports. Include features for caching responses, handling API rate limits, and exporting data in multiple formats (JSON, CSV). Add configuration options for different endpoints and parameters."
    ]
    
    for i, description in enumerate(test_cases, 1):
        print(f"\n📋 Test Case {i}: {description}")
        print("-" * 60)
        
        # Create initial state
        initial_state = AgentState(
            user_description=description,
            project_plan=None,
            tech_stack=None,
            specification=None,
            spec_approved=False,
            file_structure=None,
            dependencies=None,
            project_directory=None,
            test_results=None,
            test_passed=False,
            iteration_count=0,
            max_iterations=3,
            current_status="starting",
            error_messages=[]
        )
        
        try:
            # Run the workflow
            result = app.invoke(initial_state)
            
            # Display results
            print(f"\n📊 Results for Test Case {i}:")
            print(f"Status: {result['current_status']}")
            print(f"Tech Stack: {result['tech_stack']}")
            print(f"Files Generated: {len(result.get('file_structure', {}))}")
            print(f"Project Directory: {result.get('project_directory', 'Not created')}")
            print(f"Errors: {len(result['error_messages'])}")
            
            # Show file list
            if result.get('file_structure'):
                print("Generated Files:")
                for filename in sorted(result['file_structure'].keys()):
                    print(f"  - {filename}")
            
            if result['error_messages']:
                print(f"Errors: {result['error_messages']}")
                
        except Exception as e:
            print(f"❌ Test case failed: {e}")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    main()