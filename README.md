# AutoStream AI Agent

## 📌 Overview
This project is a conversational AI agent built for a fictional SaaS product AutoStream. The agent can understand user intent, retrieve product information using a local knowledge base (RAG), and capture high-intent leads.

---

## ⚙️ Features
- Intent detection (greeting, pricing, high-intent)
- RAG-based knowledge retrieval
- Multi-turn conversation handling
- Lead capture using mock API

---

## 🧠 Architecture
The system is built using a modular approach:

1. Intent Detection:
A rule-based classifier is used to categorize user input into greeting, pricing, or high-intent.

2. Knowledge Retrieval (RAG):
Relevant information is fetched from a local JSON file containing pricing and policies.

3. State Management:
Conversation state is maintained using Python dictionaries to store user data across multiple turns.

4. Tool Execution:
Once the user shows high intent, the agent collects required details and triggers a mock lead capture function.

This approach ensures simplicity, explainability, and easy extensibility.

---

## ▶️ How to Run

```bash
pip install -r requirements.txt
python main.py