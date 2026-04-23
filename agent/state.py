from typing import TypedDict, Literal, Optional
from langgraph.graph import MessagesState

class LeadInfo(TypedDict, total=False):
    name: Optional[str]
    email: Optional[str]
    platform: Optional[str]

class AgentState(MessagesState):
    """Extended state for the AutoStream agent."""
    intent: Literal["greeting", "inquiry", "high_intent", "unknown"]
    lead_info: LeadInfo
    lead_captured: bool
    awaiting_field: Optional[Literal["name", "email", "platform"]]
    conversation_summary: str
