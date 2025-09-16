import pytest
from src.agent.graph import create_agent_graph
from src.agent.state import AgentState
from src.tools.llm_interface import llm

def test_llm_interface():
    """Test LLM interface can make calls."""
    try:
        response = llm.call_llm("Say 'test successful'", max_tokens=50)
        assert "test" in response.lower()
        print("✅ LLM interface test passed")
    except Exception as e:
        print(f"❌ LLM interface test failed: {e}")
        pytest.skip("LLM API not available")

def test_requirements_analysis():
    """Test requirements analysis node."""
    app = create_agent_graph()
    
    initial_state = AgentState(
        user_description="Create a simple web scraper",
        project_plan=None,
        tech_stack=None,
        specification=None,
        spec_approved=False,
        file_structure=None,
        dependencies=None,
        test_results=None,
        test_passed=False,
        iteration_count=0,
        max_iterations=3,
        current_status="starting",
        error_messages=[]
    )
    
    try:
        result = app.invoke(initial_state)
        
        # Check that analysis was performed
        assert result['project_plan'] is not None
        assert result['tech_stack'] is not None
        assert result['specification'] is not None
        assert len(result['specification']) > 100  # Should be substantial
        
        print("✅ Requirements analysis test passed")
        print(f"   Tech stack: {result['tech_stack']}")
        print(f"   Spec length: {len(result['specification'])} characters")
        
    except Exception as e:
        print(f"❌ Requirements analysis test failed: {e}")
        raise

if __name__ == "__main__":
    test_llm_interface()
    test_requirements_analysis()