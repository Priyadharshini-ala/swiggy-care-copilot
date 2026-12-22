
import re
import numpy as np
from sentence_transformers import SentenceTransformer


# =====================================================
# 1. CONFIGURATION
# =====================================================

MAX_CONTEXT_TOKENS = 150

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the same sentence embedding model used in Part D.
embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)


# =====================================================
# 2. MEMORY CLASS
# =====================================================

class Memory:

    def __init__(self):

        # Part 1: Conversation buffer
        self.conversation_buffer = []

        # Part 2: Key facts
        self.key_facts = {
            "name": None,
            "city": None,
            "last_order_id": None
        }

        # Part 3: Vector memory
        self.vector_memory = []

        # User turn counter
        self.turn_number = 0


    # =================================================
    # 3. UPDATE KEY FACTS
    # =================================================

    def update_key_facts(self, message):

        # Extract customer name.
        name_match = re.search(
            r"\b(?:I am|My name is)\s+"
            r"([A-Za-z][A-Za-z'-]*)",
            message,
            re.IGNORECASE
        )

        if name_match:
            self.key_facts["name"] = name_match.group(1).title()

        # Extract city from "from Bengaluru".
        city_match = re.search(
            r"\bfrom\s+"
            r"([A-Za-z][A-Za-z'-]*(?:\s+[A-Za-z][A-Za-z'-]*){0,2})",
            message,
            re.IGNORECASE
        )

        if city_match:
            city = city_match.group(1).strip()

            city = re.split(
                r"\b(?:and|but|because|my|I|we)\b",
                city,
                flags=re.IGNORECASE
            )[0].strip()

            if city:
                self.key_facts["city"] = city.title()

        # Extract last mentioned valid order ID.
        order_match = re.search(
            r"\bORD\d{6}\b",
            message,
            re.IGNORECASE
        )

        if order_match:
            self.key_facts["last_order_id"] = (
                order_match.group(0).upper()
            )


    # =================================================
    # 4. ADD USER TURN
    # =================================================

    def add_user_turn(self, message):

        self.turn_number += 1

        # Save the complete user message.
        self.conversation_buffer.append({
            "role": "user",
            "text": message
        })

        # Update important facts.
        self.update_key_facts(message)

        # Generate normalized embedding.
        embedding = embedding_model.encode(
            message,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Store embedding and turn number.
        self.vector_memory.append({
            "turn_number": self.turn_number,
            "text": message,
            "embedding": embedding
        })


    # =================================================
    # 5. ADD AI TURN
    # =================================================

    def add_ai_turn(self, message):

        self.conversation_buffer.append({
            "role": "AI",
            "text": message
        })


    # =================================================
    # 6. READ KEY FACTS
    # =================================================

    def get_key_facts(self):

        return {
            "name": self.key_facts.get("name", "Unknown"),
            "city": self.key_facts.get("city", "Unknown"),
            "last_order_id": self.key_facts.get(
                "last_order_id", "Unknown"
            )
        }


    # =================================================
    # 7. FORMAT KEY FACTS
    # =================================================

    def key_facts_for_prompt(self):

        facts = self.get_key_facts()

        return (
            "[MEMORY]\n"
            f"Customer name: {facts.get('name', 'Unknown')}\n"
            f"Customer city: {facts.get('city', 'Unknown')}\n"
            f"Last order ID: "
            f"{facts.get('last_order_id', 'Unknown')}"
        )


    # =================================================
    # 8. COSINE SIMILARITY
    # =================================================

    def cosine_similarity(self, vector_a, vector_b):

        denominator = (
            np.linalg.norm(vector_a) *
            np.linalg.norm(vector_b)
        )

        if denominator == 0:
            return 0.0

        return float(
            np.dot(vector_a, vector_b) / denominator
        )


    # =================================================
    # 9. VECTOR MEMORY RECALL
    # =================================================

    def recall(self, query, k=2):

        if not self.vector_memory:
            return []

        query_embedding = embedding_model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Exclude the current user turn.
        past_turns = [
            item for item in self.vector_memory
            if item.get("turn_number", 0) < self.turn_number
        ]

        results = []

        for item in past_turns:

            similarity = self.cosine_similarity(
                query_embedding,
                item["embedding"]
            )

            results.append({
                "turn_number": item["turn_number"],
                "text": item["text"],
                "similarity": similarity
            })

        # Highest similarity first.
        results.sort(
            key=lambda item: item["similarity"],
            reverse=True
        )

        return results[:k]


    # =================================================
    # 10. CONTEXT WINDOW GUARD
    # =================================================

    def history_for_prompt(self):

        selected_messages = []
        total_words = 0

        # Start with the newest conversation message.
        for item in reversed(self.conversation_buffer):

            text = item.get("text", "")
            word_count = len(text.split())

            if total_words + word_count <= MAX_CONTEXT_TOKENS:

                selected_messages.append(item)
                total_words += word_count

            else:

                # Preserve a truncated version of the
                # newest message if it alone exceeds limit.
                if not selected_messages:

                    recent_words = text.split()[
                        -MAX_CONTEXT_TOKENS:
                    ]

                    selected_messages.append({
                        "role": item.get("role", "user"),
                        "text": " ".join(recent_words)
                    })

                break

        # Return messages in chronological order.
        selected_messages.reverse()

        return selected_messages
