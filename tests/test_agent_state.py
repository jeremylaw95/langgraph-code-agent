"""Unit tests for the agent state module."""

import pytest
from src.agent.state import AgentState


class TestAgentState:
    """Test suite for AgentState TypedDict."""
    
    def test_agent_state_creation_minimal(self):
        """Test creating AgentState with minimal required fields."""
        state = AgentState(
            user_description="Test description",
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
        
        assert state["user_description"] == "Test description"
        assert state["spec_approved"] is False
        assert state["test_passed"] is False
        assert state["iteration_count"] == 0
        assert state["current_status"] == "starting"
        assert state["error_messages"] == []
    
    def test_agent_state_creation_complete(self):
        """Test creating AgentState with all fields populated."""
        state = AgentState(
            user_description="Build a calculator",
            project_plan="Create a simple calculator with basic operations",
            tech_stack="python",
            specification="Detailed specification...",
            spec_approved=True,
            file_structure={"main.py": "def add(a, b): return a + b"},
            dependencies="pytest>=6.0.0",
            test_results="All tests passed",
            test_passed=True,
            iteration_count=2,
            max_iterations=3,
            current_status="complete",
            error_messages=["Warning: deprecated function used"]
        )
        
        assert state["user_description"] == "Build a calculator"
        assert state["tech_stack"] == "python"
        assert state["spec_approved"] is True
        assert state["file_structure"] == {"main.py": "def add(a, b): return a + b"}
        assert state["test_passed"] is True
        assert state["current_status"] == "complete"
    
    def test_agent_state_modification(self):
        """Test modifying AgentState fields."""
        state = AgentState(
            user_description="Test",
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
        
        state["project_plan"] = "Updated plan"
        state["tech_stack"] = "python"
        state["current_status"] = "planning"
        state["iteration_count"] = 1
        state["error_messages"].append("Test error")
        
        assert state["project_plan"] == "Updated plan"
        assert state["tech_stack"] == "python"
        assert state["current_status"] == "planning"
        assert state["iteration_count"] == 1
        assert "Test error" in state["error_messages"]
    
    def test_agent_state_workflow_simulation(self):
        """Test simulating a typical workflow using AgentState."""
        state = AgentState(
            user_description="Create a simple web server",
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
        
        # Phase 1: Planning
        state["current_status"] = "planning"
        state["project_plan"] = "Build a Flask web server with REST API"
        state["tech_stack"] = "python"
        
        # Phase 2: Generation
        state["current_status"] = "generating"
        state["file_structure"] = {"app.py": "from flask import Flask"}
        state["spec_approved"] = True
        
        # Phase 3: Complete
        state["current_status"] = "complete"
        state["test_passed"] = True
        
        assert state["current_status"] == "complete"
        assert state["tech_stack"] == "python"
        assert state["test_passed"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])