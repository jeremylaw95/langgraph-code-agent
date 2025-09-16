# LangGraph setup - placeholder for Phase 1
from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes import (
    parse_requirements_node,
    generate_spec_node,
    generate_code_structure_node,
    generate_tests_node,
    write_project_files_node,
    placeholder_end_node
)

def create_agent_graph():
    """Create the LangGraph workflow."""
    
    # Initialize the graph
    workflow = StateGraph(AgentState)
    
    # Add all nodes
    workflow.add_node("parse_requirements", parse_requirements_node)
    workflow.add_node("generate_spec", generate_spec_node)
    workflow.add_node("generate_code", generate_code_structure_node)
    workflow.add_node("generate_tests", generate_tests_node)
    workflow.add_node("write_files", write_project_files_node)
    workflow.add_node("end", placeholder_end_node)
    
    # Add edges (linear flow for Phase 3)
    workflow.add_edge("parse_requirements", "generate_spec")
    workflow.add_edge("generate_spec", "generate_code")
    workflow.add_edge("generate_code", "generate_tests")
    workflow.add_edge("generate_tests", "write_files")
    workflow.add_edge("write_files", "end")
    workflow.add_edge("end", END)
    
    # Set entry point
    workflow.set_entry_point("parse_requirements")
    
    return workflow.compile()