import json
from pathlib import Path
from typing import List, Dict, Any

class AutoStreamRAG:
    """Simple RAG system for AutoStream knowledge base."""
    
    def __init__(self, kb_path: str = "knowledge_base/autostream_kb.json"):
        self.kb_path = Path(kb_path)
        self.knowledge_base = self._load_knowledge_base()
        self.chunks = self._create_chunks()
    
    def _load_knowledge_base(self) -> Dict[str, Any]:
        with open(self.kb_path, "r") as f:
            return json.load(f)
    
    def _create_chunks(self) -> List[Dict[str, str]]:
        """Flatten knowledge base into searchable chunks."""
        chunks = []
        
        # Pricing chunks
        for plan_key, plan_data in self.knowledge_base["pricing"].items():
            chunk = {
                "topic": "pricing",
                "subtopic": plan_key,
                "content": f"{plan_data['name']}: {plan_data['price']}. Features: {', '.join(plan_data['features'])}"
            }
            chunks.append(chunk)
        
        # Policy chunks
        for policy_key, policy_content in self.knowledge_base["policies"].items():
            chunks.append({
                "topic": "policies",
                "subtopic": policy_key,
                "content": policy_content
            })
        
        # Product info
        product = self.knowledge_base["product"]
        chunks.append({
            "topic": "product",
            "subtopic": "description",
            "content": product["description"]
        })
        chunks.append({
            "topic": "product",
            "subtopic": "platforms",
            "content": f"Supported platforms: {', '.join(product['platforms'])}"
        })
        
        return chunks
    
    def retrieve(self, query: str, top_k: int = 3) -> str:
        """
        Simple keyword-based retrieval.
        For production, replace with vector similarity search.
        """
        query_lower = query.lower()
        scored_chunks = []
        
        # Keyword matching with weights
        keywords = {
            "pricing": ["price", "cost", "plan", "subscription", "pay", "money", "pricing", "basic", "pro"],
            "policies": ["refund", "cancel", "support", "trial", "policy"],
            "product": ["feature", "what", "how", "platform", "integration", "autostream", "edit", "video"]
        }
        
        for chunk in self.chunks:
            score = 0
            topic = chunk["topic"]
            
            # Topic-based scoring
            for keyword in keywords.get(topic, []):
                if keyword in query_lower:
                    score += 2
            
            # Direct content matching
            content_words = chunk["content"].lower().split()
            for word in query_lower.split():
                if word in content_words:
                    score += 1
            
            if score > 0:
                scored_chunks.append((score, chunk))
        
        # Sort by score and take top_k
        scored_chunks.sort(key=lambda x: x[0], reverse=True)
        top_chunks = [chunk for _, chunk in scored_chunks[:top_k]]
        
        if not top_chunks:
            return "No relevant information found in the knowledge base."
        
        # Format retrieved context
        context = "Retrieved Information:\n"
        for chunk in top_chunks:
            context += f"- [{chunk['topic'].upper()}] {chunk['content']}\n"
        
        return context

# Singleton instance
rag_system = AutoStreamRAG()

def retrieve_knowledge(query: str) -> str:
    """Retrieve relevant knowledge for a query."""
    return rag_system.retrieve(query)
