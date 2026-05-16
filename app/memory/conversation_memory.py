from typing import Dict, Any


class ConversationMemory:
    def __init__(self):
        self.state: Dict[str, Any] = {
            "active_company": None,
            "active_metrics": [],
            "active_period": None,
            "previous_comparison": None,
            "last_generated_output": None,
            "conversation_goal": None,
        }

    def update(self, updates: Dict[str, Any]):
        self.state.update({k: v for k, v in updates.items() if v is not None})

    def resolve_follow_up(self, query: str) -> Dict[str, Any]:
        return {
            "query": query,
            "resolved_entities": self.state.get("active_metrics", []),
            "resolved_period": self.state.get("active_period"),
        }

    def summarize(self) -> Dict[str, Any]:
        return self.state.copy()
