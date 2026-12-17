from typing import List, Dict, Any

class ConversationMemory:
    """Manages multi-turn conversation history for session context."""
    
    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self.history: List[Dict[str, str]] = []

    def add_user_message(self, content: str) -> None:
        """Add user message to history."""
        self.history.append({"role": "user", "content": content})
        self._trim()

    def add_assistant_message(self, content: str) -> None:
        """Add assistant response to history."""
        self.history.append({"role": "assistant", "content": content})
        self._trim()

    def get_context_prompt(self, current_prompt: str) -> str:
        """
        Build full multi-turn context prompt for LLM request.
        """
        if not self.history:
            return current_prompt

        context_blocks = []
        for msg in self.history:
            role_name = "User" if msg["role"] == "user" else "Assistant"
            context_blocks.append(f"{role_name}: {msg['content']}")
        
        context_blocks.append(f"User: {current_prompt}")
        return "\n\n".join(context_blocks)

    def clear(self) -> None:
        """Clear conversation history."""
        self.history.clear()

    def _trim(self) -> None:
        """Keep history within max turns."""
        if len(self.history) > self.max_turns * 2:
            self.history = self.history[-(self.max_turns * 2):]
