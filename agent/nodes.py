from typing import Dict, Any, Literal
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from agent.state import AgentState, LeadInfo
from agent.rag import retrieve_knowledge
from agent.tools import mock_lead_capture, validate_email, validate_platform

# Initialize LLM
llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

SYSTEM_PROMPT = """You are a helpful sales assistant for AutoStream, an AI-powered video editing platform for content creators.

Your responsibilities:
1. Answer questions about AutoStream's pricing, features, and policies accurately
2. Identify when users show high intent to purchase or sign up
3. Collect lead information (name, email, platform) from high-intent users
4. Be friendly, professional, and helpful

When you detect high intent (user wants to try, sign up, purchase, or start using the product), smoothly transition to collecting their information.

Current conversation context:
{context}

Retrieved knowledge (use this to answer questions):
{knowledge}
"""


def classify_intent(state: AgentState) -> AgentState:
    """Classify the user's intent from their latest message."""
    messages = state["messages"]
    if not messages:
        return {**state, "intent": "unknown"}
    
    last_message = messages[-1]
    if not isinstance(last_message, HumanMessage):
        return state
    
    user_input = last_message.content.lower()
    
    # High intent signals
    high_intent_keywords = [
        "sign up", "signup", "try", "start", "subscribe", "purchase",
        "buy", "get started", "interested", "want to use", "ready to",
        "i want", "i'd like", "sounds good", "let's do it", "i'll take",
        "how do i start", "how can i start", "where do i sign"
    ]
    
    # Inquiry signals
    inquiry_keywords = [
        "price", "cost", "plan", "feature", "how much", "what is",
        "tell me about", "explain", "difference", "compare", "refund",
        "support", "trial", "cancel", "policy"
    ]
    
    # Greeting signals
    greeting_keywords = [
        "hi", "hello", "hey", "good morning", "good afternoon",
        "good evening", "howdy", "what's up", "sup"
    ]
    
    # Check for high intent first (highest priority)
    if any(keyword in user_input for keyword in high_intent_keywords):
        return {**state, "intent": "high_intent"}
    
    # Check for inquiry
    if any(keyword in user_input for keyword in inquiry_keywords):
        return {**state, "intent": "inquiry"}
    
    # Check for greeting
    if any(keyword in user_input for keyword in greeting_keywords):
        return {**state, "intent": "greeting"}
    
    return {**state, "intent": "unknown"}


def handle_greeting(state: AgentState) -> AgentState:
    """Handle casual greetings."""
    response = AIMessage(content=(
        "Hey there! 👋 Welcome to AutoStream! I'm here to help you learn about "
        "our AI-powered video editing platform. Whether you're a YouTuber, "
        "Instagram creator, or TikToker, we've got tools to make your editing "
        "workflow a breeze.\n\n"
        "What would you like to know? I can tell you about our pricing, features, "
        "or answer any questions you have!"
    ))
    
    return {
        **state,
        "messages": state["messages"] + [response]
    }


def handle_inquiry(state: AgentState) -> AgentState:
    """Handle product/pricing inquiries using RAG."""
    
    last_message = state["messages"][-1]
    query = last_message.content

    # Retrieve knowledge
    knowledge = retrieve_knowledge(query)

    context = ""
    if state.get("conversation_summary"):
        context = f"Previous context: {state['conversation_summary']}"

    system_msg = SystemMessage(content=SYSTEM_PROMPT.format(
        context=context,
        knowledge=knowledge
    ))

    response = AIMessage(content=(
    "AutoStream is an AI-powered video editing platform.\n\n"
    "💰 Pricing Plans:\n"
    "- Basic: Affordable for beginners\n"
    "- Pro: Advanced editing + automation\n"
    "- Enterprise: Full-scale solutions\n\n"
    "✨ Features:\n"
    "- AI video editing\n"
    "- Automation tools\n"
    "- Multi-platform integration (YouTube, Instagram, TikTok)\n\n"
    "Let me know if you want to get started! 🚀"
))

    return {
        **state,
        "messages": state["messages"] + [response]
    }

def handle_high_intent(state: AgentState) -> AgentState:
    """Handle high-intent users by initiating lead capture."""
    lead_info = state.get("lead_info", {})
    
    # Determine what information we still need
    missing_fields = []
    if not lead_info.get("name"):
        missing_fields.append("name")
    if not lead_info.get("email"):
        missing_fields.append("email")
    if not lead_info.get("platform"):
        missing_fields.append("platform")
    
    if not missing_fields:
        # All info collected, shouldn't reach here
        return state
    
    # Ask for the first missing field
    awaiting_field = missing_fields[0]
    
    prompts = {
        "name": (
            "That's great to hear! 🎉 I'd love to get you set up with AutoStream. "
            "To get started, could you tell me your name?"
        ),
        "email": f"Nice to meet you, {lead_info.get('name', 'there')}! What's your email address so we can send you the setup details?",
        "platform": "Perfect! And which platform do you primarily create content for? (YouTube, Instagram, TikTok, etc.)"
    }
    
    response = AIMessage(content=prompts[awaiting_field])
    
    return {
        **state,
        "messages": state["messages"] + [response],
        "awaiting_field": awaiting_field
    }


def collect_lead_info(state: AgentState) -> AgentState:
    """Collect lead information from user responses."""
    last_message = state["messages"][-1]
    if not isinstance(last_message, HumanMessage):
        return state
    
    user_input = last_message.content.strip()
    awaiting_field = state.get("awaiting_field")
    lead_info = dict(state.get("lead_info", {}))
    
    if awaiting_field == "name":
        lead_info["name"] = user_input
    elif awaiting_field == "email":
        if validate_email(user_input):
            lead_info["email"] = user_input
        else:
            response = AIMessage(content="Hmm, that doesn't look like a valid email. Could you double-check and try again?")
            return {
                **state,
                "messages": state["messages"] + [response]
            }
    elif awaiting_field == "platform":
        # Accept any platform input, normalize common ones
        lead_info["platform"] = user_input.title()
    
    return {
        **state,
        "lead_info": lead_info,
        "awaiting_field": None
    }


def execute_lead_capture(state: AgentState) -> AgentState:
    """Execute the lead capture tool when all info is collected."""
    lead_info = state.get("lead_info", {})
    
    # Verify all fields are present
    if not all([lead_info.get("name"), lead_info.get("email"), lead_info.get("platform")]):
        return state
    
    # Execute the mock lead capture
    result = mock_lead_capture(
        name=lead_info["name"],
        email=lead_info["email"],
        platform=lead_info["platform"]
    )
    
    if result["success"]:
        response = AIMessage(content=(
            f"Awesome, {lead_info['name']}! 🚀 You're all set! I've registered your interest "
            f"and our team will send setup instructions to {lead_info['email']} shortly.\n\n"
            f"Since you're creating content for {lead_info['platform']}, you're going to love "
            f"our direct upload integration. Keep an eye on your inbox!\n\n"
            f"Is there anything else you'd like to know about AutoStream?"
        ))
    else:
        response = AIMessage(content="Oops! Something went wrong on our end. Could you try again?")
    
    return {
        **state,
        "messages": state["messages"] + [response],
        "lead_captured": True
    }


def route_by_intent(state: AgentState) -> Literal["greeting", "inquiry", "high_intent", "collect_info", "capture_lead"]:
    """Route to the appropriate handler based on state."""
    
    # If we're awaiting lead info, continue collection
    if state.get("awaiting_field"):
        return "collect_info"
    
    # Check if we have partial lead info and high intent
    lead_info = state.get("lead_info", {})
    has_all_info = all([
        lead_info.get("name"),
        lead_info.get("email"),
        lead_info.get("platform")
    ])
    
    # If all info collected and not yet captured, execute capture
    if has_all_info and not state.get("lead_captured"):
        return "capture_lead"
    
    # Otherwise route by intent
    intent = state.get("intent", "unknown")
    
    if intent == "greeting":
        return "greeting"
    elif intent == "high_intent":
        return "high_intent"
    else:
        return "inquiry"
