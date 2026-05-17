from typing import Any, Dict, List

from app.memory.conversation_memory import ConversationMemory


class MemoryManager:
    def __init__(self, compress_every: int = 4):
        self.short_term = ConversationMemory()
        self.analytical = ConversationMemory()
        self.output_memory: List[Dict[str, Any]] = []
        self.entity_memory: List[str] = []
        self.compress_every = compress_every
        self._interaction_count = 0

    def resolve_query(self, query: str) -> Dict[str, Any]:
        return self.short_term.resolve_follow_up(query)

    def update_short_term(self, updates: Dict[str, Any]):
        self.short_term.update(updates)
        self._interaction_count += 1
        if self._interaction_count % self.compress_every == 0:
            self.compress()

    def update_analytical(self, updates: Dict[str, Any]):
        self.analytical.update(updates)

    def add_output(self, output: Dict[str, Any]):
        self.output_memory.append(output)
        modality = output.get("modality")
        if modality:
            self.short_term.update({"last_generated_output": modality})

    def add_entity(self, entity: str):
        if entity and entity not in self.entity_memory:
            self.entity_memory.append(entity)

    def compress(self):
        summary = {
            "active_company": self.short_term.state.get("active_company"),
            "active_metrics": self.short_term.state.get("active_metrics", [])[-3:],
            "active_period": self.short_term.state.get("active_period"),
            "conversation_goal": self.short_term.state.get("conversation_goal"),
            "last_output": self.short_term.state.get("last_generated_output"),
        }
        self.analytical.update(summary)
        if len(self.output_memory) > 6:
            self.output_memory = self.output_memory[-6:]

    def summarize(self) -> Dict[str, Any]:
        return {
            "short_term": self.short_term.summarize(),
            "analytical": self.analytical.summarize(),
            "outputs": self.output_memory[-3:],
            "entities": self.entity_memory[-10:],
        }
