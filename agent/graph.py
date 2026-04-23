from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from agent.state import AgentState
from agent.nodes import (
    classify_intent,
    handle_greeting,
    handle_inquiry,
    handle_high_intent,
    collect_lead_info,
    execute_lead_capture,
    route_by_intent
)


def create_agent_graph():
    """Build the AutoStream agent graph."""
    
    # Initialize the graph with our state schema
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("greeting", handle_greeting)
    graph.add_node("inquiry", handle_inquiry)
    graph.add_node("high_intent", handle_high_intent)
    graph.add_node("collect_info", collect_lead_info)
    graph.add_node("capture_lead", execute_lead_capture)
    
    # Set entry point
    graph.set_entry_point("classify_intent")
    
    # Add conditional edges from intent classification
    graph.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "greeting": "greeting",
            "inquiry": "inquiry",
            "high_intent": "high_intent",
            "collect_info": "collect_info",
            "capture_lead": "capture_lead"
        }
    )
    
    # After collecting info, check if we need more or can capture
    graph.add_conditional_edges(
        "collect_info",
        lambda state: "capture_lead" if all([
            state.get("lead_info", {}).get("name"),
            state.get("lead_info", {}).get("email"),
            state.get("lead_info", {}).get("platform")
        ]) else "high_intent",
        {
            "capture_lead": "capture_lead",
            "high_intent": "high_intent"
        }
    )
    
    # Terminal nodes
    graph.add_edge("greeting", END)
    graph.add_edge("inquiry", END)
    graph.add_edge("high_intent", END)
    graph.add_edge("capture_lead", END)
    
    # Compile with memory for state persistence
    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


# Create the agent instance
agent = create_agent_graph()
