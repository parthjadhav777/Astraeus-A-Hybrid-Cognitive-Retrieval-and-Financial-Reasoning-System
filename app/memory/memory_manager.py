from app.memory.conversation_memory import ConversationMemory


class MemoryManager:
    def __init__(self):
        self.short_term = ConversationMemory()
        self.analytical = ConversationMemory()
        self.output_memory = []
        self.entity_memory = []

    def update_short_term(self, updates):
        self.short_term.update(updates)

    def update_analytical(self, updates):
        self.analytical.update(updates)

    def add_output(self, output):
        self.output_memory.append(output)

    def add_entity(self, entity):
        self.entity_memory.append(entity)

    def summarize(self):
        return {
            "short_term": self.short_term.summarize(),
            "analytical": self.analytical.summarize(),
            "outputs": self.output_memory,
            "entities": self.entity_memory,
        }
