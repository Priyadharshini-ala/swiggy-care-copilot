
import re

from src.tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy
)

from src.llm import build_prompt, mock_llm
from src.memory import Memory


# --------------------------------------------------
# 1. Extract order ID
# --------------------------------------------------

def extract_order_id(message):

    match = re.search(r"\bORD\d{6}\b", message.upper())

    if match:
        return match.group(0)

    return None


# --------------------------------------------------
# 2. Classify customer message
# --------------------------------------------------

def classify_ticket(message):

    text = message.lower().strip()

    # Late delivery
    late_keywords = [
        "late", "delay", "delayed", "compensation",
        "long wait", "long time", "waited too long",
        "after a long wait", "arrived late",
        "delivered late", "bit late", "not on time"
    ]

    if any(word in text for word in late_keywords):
        return "late_delivery"

    # Wrong or missing item
    elif any(word in text for word in [
        "missing", "wrong item", "wrong food",
        "incorrect item", "received the wrong",
        "wrong order", "missing item"
    ]):
        return "wrong_or_missing_item"

    # Payment failure or duplicate payment
    elif any(word in text for word in [
        "payment failed", "payment failure",
        "transaction failed", "payment deducted",
        "deducted twice", "charged twice",
        "double charged", "duplicate payment",
        "charged two times"
    ]):
        return "payment_failure"

    # Refund timeline questions
    elif "refund" in text and any(word in text for word in [
        "timeline", "time", "when", "upi"
    ]):
        return "policy_question"

    # Refund status and refund requests
    elif any(word in text for word in [
        "refund", "money back", "check my refund"
    ]):
        return "refund_status"

    # Food quality
    elif any(word in text for word in [
        "cold", "taste", "quality", "spoiled"
    ]):
        return "food_quality"

    # App or account
    elif any(word in text for word in [
        "login", "app", "account", "password"
    ]):
        return "app_or_account"

    return "policy_question"


def run_agent(message, memory=None):

    if memory is None:
        memory = Memory()

    trace = []

    trace.append({
        "step": "Perceive",
        "message": message
    })

    # Validate message
    if not isinstance(message, str) or not message.strip():

        response = "Sorry, please provide your question."

        return {
            "response": response,
            "trace": trace,
            "memory": memory,
            "session": memory
        }

    message = message.strip()

    category = classify_ticket(message)

    order_id = extract_order_id(message)

    trace.append({
        "step": "Perceive",
        "order_id": order_id,
        "category": category
    })

    # Store customer message
    memory.add_user_turn(message)

    # --------------------------------------------------
    # 4. Check malformed order ID
    # Only identifiers containing digits are checked.
    # Ordinary word "order" is not an order ID.
    # --------------------------------------------------

    possible_order_id = re.search(
        r"\bORD[A-Z0-9]*\d[A-Z0-9]*\b",
        message.upper()
    )

    if possible_order_id and order_id is None:

        response = (
            "Sorry, the order ID format is invalid. "
            "Please provide an ID such as ORD000266."
        )

        memory.add_ai_turn(response)

        trace.append({
            "step": "Reason",
            "decision": "Refuse malformed order ID",
            "tool": None
        })

        return {
            "response": response,
            "trace": trace,
            "memory": memory,
            "session": memory
        }

    # --------------------------------------------------
    # Retrieve previous customer complaint
    # --------------------------------------------------

    follow_up_phrases = [
        "previous complaint",
        "previous issue",
        "earlier complaint",
        "last complaint",
        "remind me about my complaint",
        "what was my complaint",
        "what did i complain about"
    ]

    if any(
        phrase in message.lower()
        for phrase in follow_up_phrases
    ):

        conversation = memory.conversation_buffer

        previous_complaint = None
        previous_response = None

        complaint_keywords = [
            "complaint", "late", "delay",
            "wrong", "missing", "cold",
            "stale", "payment", "refund",
            "order", "food", "delivery"
        ]

        # Search earlier user messages, excluding current message
        for index in range(len(conversation) - 2, -1, -1):

            item = conversation[index]

            if item.get("role", "").lower() == "user":

                previous_text = item.get("text", "")

                if any(
                    word in previous_text.lower()
                    for word in complaint_keywords
                ):

                    previous_complaint = previous_text

                    # Find the AI response belonging to this complaint
                    for next_item in conversation[index + 1:]:

                        if next_item.get("role", "").lower() in [
                            "ai", "assistant"
                        ]:

                            previous_response = next_item.get("text", "")
                            break

                    break

        if previous_complaint is not None:

            response = (
                "Your previous complaint was: "
                + previous_complaint
            )

            if previous_response:
                response += (
                    "\\nMy previous response was: "
                    + previous_response
                )

            trace.append({
                "step": "Reason",
                "decision": "Retrieve previous complaint from conversation memory"
            })

        else:

            response = (
                "I could not find a previous complaint "
                "in this conversation."
            )

            trace.append({
                "step": "Reason",
                "decision": "No previous complaint found in conversation memory"
            })

        memory.add_ai_turn(response)

        return {
            "response": response,
            "trace": trace,
            "memory": memory,
            "session": memory
        }

    # --------------------------------------------------
    # 5. Turn 11: Retrieve customer key facts
    # --------------------------------------------------

    if (
        "which order" in message.lower()
        and "name" in message.lower()
    ):

        facts = memory.get_key_facts()

        response = (
            f"Your name is {facts['name']}. "
            f"The order you complained about is "
            f"{facts['last_order_id']}."
        )

        trace.append({
            "step": "Reason",
            "decision": "Retrieve customer information from key facts",
            "tool": None
        })

        memory.add_ai_turn(response)

        return {
            "response": response,
            "trace": trace,
            "memory": memory,
            "session": memory
        }

    # --------------------------------------------------
    # 6. Turn 12: Retrieve previous question using vector memory
    # --------------------------------------------------

    if (
        "changing my number" in message.lower()
        or "change my number" in message.lower()
    ):

        recalled_turns = memory.recall(
            message,
            k=len(memory.vector_memory)
        )

        mobile_turn = None

        for item in recalled_turns:

            previous_text = item["text"].lower()

            if (
                "mobile number" in previous_text
                or "registered number" in previous_text
            ):

                mobile_turn = item
                break

        if mobile_turn is not None:

            response = (
                f"You asked this in Turn "
                f"{mobile_turn['turn_number']}: "
                f"'{mobile_turn['text']}'. "
                f"Similarity score: "
                f"{mobile_turn['similarity']:.4f}."
            )

            trace.append({
                "step": "Reason",
                "decision": "Retrieve previous question using vector memory",
                "recalled_turn": mobile_turn["turn_number"],
                "similarity": mobile_turn["similarity"]
            })

        else:

            response = (
                "I could not find your earlier "
                "mobile number question."
            )

            trace.append({
                "step": "Reason",
                "decision": "No matching mobile number question found"
            })

        memory.add_ai_turn(response)

        return {
            "response": response,
            "trace": trace,
            "memory": memory,
            "session": memory
        }

    # --------------------------------------------------
    # 7. Retrieve remembered order ID for late delivery
    # --------------------------------------------------

    remembered_facts = memory.get_key_facts()

    if order_id is None and category == "late_delivery":

        remembered_order_id = remembered_facts.get("last_order_id")

        if remembered_order_id not in [None, "Unknown"]:

            order_id = remembered_order_id

    # --------------------------------------------------
    # 8. Greeting without order ID
    # --------------------------------------------------

    greeting_words = ["hi", "hello", "hey"]

    if (
        category == "policy_question"
        and order_id is None
        and message.lower().strip("!.,? ") in greeting_words
    ):

        response = (
            "Thank you for sharing. "
            "I will keep this information in mind."
        )

        memory.add_ai_turn(response)

        return {
            "response": response,
            "trace": trace,
            "memory": memory,
            "session": memory
        }

    # --------------------------------------------------
    # 9. Get order details when an ID is supplied
    # --------------------------------------------------

    if order_id is not None:

        trace.append({
            "step": "Act",
            "tool": "get_order_details",
            "action_input": order_id
        })

        details = get_order_details(order_id)

        trace.append({
            "step": "Observe",
            "tool": "get_order_details",
            "observation": details
        })

        if "error" in details:

            response = (
                "Sorry, I could not find that order. "
                "Please check the order ID."
            )

            memory.add_ai_turn(response)

            return {
                "response": response,
                "trace": trace,
                "memory": memory,
                "session": memory
            }

    # --------------------------------------------------
    # 10. Late delivery compensation
    # --------------------------------------------------

    if category == "late_delivery":

        if order_id is None:

            response = (
                "Please share your order ID "
                "so I can check the delivery delay."
            )

        else:

            trace.append({
                "step": "Reason",
                "decision": "Check late delivery compensation"
            })

            trace.append({
                "step": "Act",
                "tool": "check_delay_compensation",
                "action_input": order_id
            })

            result = check_delay_compensation(order_id)

            trace.append({
                "step": "Observe",
                "tool": "check_delay_compensation",
                "observation": result
            })

            if "error" in result:

                response = (
                    "Sorry, I could not calculate the compensation."
                )

            elif result["compensation_inr"] > 0:

                response = (
                    f"Your order was delayed by "
                    f"{result['delay_min']} minutes. "
                    f"Your compensation under policy "
                    f"{result['policy_id']} is INR "
                    f"{result['compensation_inr']}."
                )

            else:

                response = (
                    f"Your order was delayed by "
                    f"{result['delay_min']} minutes. "
                    "According to policy P01, "
                    "no compensation is applicable."
                )

    # --------------------------------------------------
    # 11. Refund risk check
    # --------------------------------------------------

    elif category == "refund_status":

        if order_id is None:

            response = (
                "Please share your order ID "
                "to check the refund status."
            )

        else:

            trace.append({
                "step": "Reason",
                "decision": "Check refund risk"
            })

            trace.append({
                "step": "Act",
                "tool": "predict_refund_risk",
                "action_input": order_id
            })

            result = predict_refund_risk(order_id)

            trace.append({
                "step": "Observe",
                "tool": "predict_refund_risk",
                "observation": result
            })

            if "error" in result:

                response = (
                    "Sorry, I could not check the refund risk."
                )

            else:

                response = (
                    f"Refund risk probability for order "
                    f"{order_id} is "
                    f"{result['refund_risk_probability']:.2f}. "
                    f"High risk: {result['is_high_risk']}."
                )

    # --------------------------------------------------
    # 12. Other questions: Use RAG policy search
    # --------------------------------------------------

    else:

        trace.append({
            "step": "Reason",
            "decision": "Search relevant policy"
        })

        trace.append({
            "step": "Act",
            "tool": "search_policy",
            "action_input": message
        })

        policy_result = search_policy(message)

        trace.append({
            "step": "Observe",
            "tool": "search_policy",
            "observation": policy_result
        })

        if "error" in policy_result:

            response = "Sorry, I could not search the policy."

        else:

            chunks = policy_result["results"]

            memory_history = memory.history_for_prompt()

            key_facts_text = memory.key_facts_for_prompt()

            if key_facts_text:
                memory_history.insert(0, key_facts_text)

            recalled_turns = memory.recall(message, k=2)

            for recalled in recalled_turns:

                memory_history.append(
                    "Previous conversation turn "
                    + str(recalled["turn_number"])
                    + ": "
                    + recalled["text"]
                )

            prompt = build_prompt(
                message,
                chunks,
                history=memory_history,
                sufficient=bool(chunks)
            )

            response = mock_llm(prompt)

    # --------------------------------------------------
    # 13. Store assistant response
    # --------------------------------------------------

    memory.add_ai_turn(response)

    return {
        "response": response,
        "trace": trace,
        "memory": memory,
        "session": memory
    }
