from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print("API Key loaded:", api_key)
from langchain_core.messages import HumanMessage
from agent.graph import agent
from agent.state import AgentState
import uuid


def run_conversation():
    """Run an interactive conversation with the AutoStream agent."""
    
    # Create a unique thread ID for this conversation
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    print("\n" + "="*60)
    print("🎬 Welcome to AutoStream AI Assistant")
    print("Type 'quit' or 'exit' to end the conversation")
    print("="*60 + "\n")
    
    while True:
        # Get user input
        user_input = input("You: ").strip()
        
        if user_input.lower() in ["quit", "exit", "q"]:
            print("\nThanks for chatting! Goodbye! 👋")
            break
        
        if not user_input:
            continue
        
        # Create the input state
        input_state = {
            "messages": [HumanMessage(content=user_input)]
        }
        
        # Invoke the agent
        result = agent.invoke(input_state, config)
        
        # Extract and print the response
        messages = result.get("messages", [])
        if messages:
            last_message = messages[-1]
            print(f"\nAutoStream: {last_message.content}\n")


def demo_conversation():
    """Run a scripted demo conversation."""
    
    demo_messages = [
        "Hi, tell me about your pricing.",
        "What's included in the Pro plan?",
        "That sounds good, I want to try the Pro plan for my YouTube channel.",
        "Alex Chen",
        "alex.chen@example.com",
        "YouTube"
    ]
    
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    print("\n" + "="*60)
    print("🎬 AutoStream Agent Demo")
    print("="*60 + "\n")
    
    for msg in demo_messages:
        print(f"User: {msg}")
        
        input_state = {
            "messages": [HumanMessage(content=msg)]
        }
        
        result = agent.invoke(input_state, config)
        
        messages = result.get("messages", [])
        if messages:
            last_message = messages[-1]
            print(f"Agent: {last_message.content}\n")
        
        print("-" * 40 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_conversation()
    else:
        run_conversation()
