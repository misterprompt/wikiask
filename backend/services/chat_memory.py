"""
💾 CHAT MEMORY MANAGER
======================
Manages unlimited conversation history with automatic summarization.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class ChatMemory:
    """
    Manages conversation memory with unlimited storage and smart summarization.
    """
    
    def __init__(self):
        # In-memory storage (keyed by conversation_id)
        self.conversations: Dict[str, List[Dict]] = {}
        self.summaries: Dict[str, str] = {}
        logger.info("💾 Chat Memory initialized")
    
    def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ):
        """Add a message to conversation history."""
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = []
        
        message = {
            "role": role,  # "user" or "assistant"
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        self.conversations[conversation_id].append(message)
        logger.debug(f"Added {role} message to {conversation_id}")
    
    def get_messages(
        self,
        conversation_id: str,
        limit: Optional[int] = None
    ) -> List[Dict]:
        """Get conversation messages."""
        messages = self.conversations.get(conversation_id, [])
        
        if limit:
            return messages[-limit:]
        return messages
    
    def get_context_for_ai(
        self,
        conversation_id: str,
        max_messages: int = 6  # Réduit de 30 à 6 pour éviter les répétitions
    ) -> List[Dict[str, str]]:
        """
        Get conversation context optimized for AI.
        
        Returns recent messages + summary of older ones.
        Format: [{"role": "user", "content": "..."}, ...]
        """
        all_messages = self.get_messages(conversation_id)
        
        if len(all_messages) <= max_messages:
            # All messages fit in context
            return [
                {"role": msg["role"], "content": msg["content"]}
                for msg in all_messages
            ]
        
        # Need to summarize old messages
        old_messages = all_messages[:-max_messages]
        recent_messages = all_messages[-max_messages:]
        
        # Create summary of old messages
        summary = self._create_summary(conversation_id, old_messages)
        
        # Build context: summary + recent messages
        context = []
        
        if summary:
            context.append({
                "role": "system",
                "content": f"Résumé de la conversation précédente:\n{summary}"
            })
        
        context.extend([
            {"role": msg["role"], "content": msg["content"]}
            for msg in recent_messages
        ])
        
        return context
    
    def _create_summary(
        self,
        conversation_id: str,
        messages: List[Dict]
    ) -> str:
        """Create a concise summary of messages."""
        # Simple summary: list main topics discussed
        topics = []
        for msg in messages:
            if msg["role"] == "user":
                # Extract first few words as topic
                content = msg["content"][:50]
                topics.append(content)
        
        if not topics:
            return ""
        
        # Limit to 5 most recent topics
        topics = topics[-5:]
        summary = "Sujets abordés: " + ", ".join(topics)
        
        # Cache summary
        self.summaries[conversation_id] = summary
        
        return summary
    
    def clear_conversation(self, conversation_id: str):
        """Clear a conversation history."""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
        if conversation_id in self.summaries:
            del self.summaries[conversation_id]
        logger.info(f"Cleared conversation {conversation_id}")
    
    def export_conversation(
        self,
        conversation_id: str,
        format: str = "json"
    ) -> str:
        """Export conversation in specified format."""
        messages = self.get_messages(conversation_id)
        
        if format == "json":
            return json.dumps(messages, indent=2, ensure_ascii=False)
        
        elif format == "text":
            lines = []
            for msg in messages:
                role = "User" if msg["role"] == "user" else "AI"
                timestamp = msg["timestamp"]
                content = msg["content"]
                lines.append(f"[{timestamp}] {role}: {content}")
            return "\n\n".join(lines)
        
        return ""
    
    def get_stats(self, conversation_id: str) -> Dict[str, Any]:
        """Get conversation statistics."""
        messages = self.get_messages(conversation_id)
        
        user_messages = [m for m in messages if m["role"] == "user"]
        ai_messages = [m for m in messages if m["role"] == "assistant"]
        
        return {
            "total_messages": len(messages),
            "user_messages": len(user_messages),
            "ai_messages": len(ai_messages),
            "started_at": messages[0]["timestamp"] if messages else None,
            "last_message_at": messages[-1]["timestamp"] if messages else None
        }


# Singleton
chat_memory = ChatMemory()
