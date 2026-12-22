
"""
Part D: Prompt Builder and Mock LLM
Swiggy Care Copilot

No external LLM API is used.
The mock LLM is deterministic.
"""

import os
import re
import sys

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = "/content/drive/MyDrive/swiggy-care-copilot"

# Add project folder to Python path
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from src.rag import retrieve, load_store

PROMPT_PATH = os.path.join(
    PROJECT_DIR, "prompts", "system_prompt.md"
)


# --------------------------------------------------
# 2. STATIC SYSTEM PROMPT
# --------------------------------------------------

STATIC_PROMPT = """
# Goal

Answer the customer's care-policy question using
only the supplied retrieved context.

# Context

Use only the retrieved policy chunks or conversation
memory provided with the current query.

Each chunk must have a source tag such as [P01]
or [MEMORY].

# Constraint

1. Answer only using the provided context.
2. Never invent a policy or threshold.
3. Cite the policy ID in square brackets.
4. If the context is insufficient, say so plainly.
5. Keep the answer under 80 words.
6. A memory source must be cited as [MEMORY].
7. Never guess when the context is insufficient.

# Format

Answer: <grounded answer with citation>

If context is insufficient, return exactly:

No policy found for this question.

# Example

Example 1: Policy answer

Context:
[P01]
A delivery delay of 30 minutes or more qualifies
for compensation of INR 50.

Question:
My food arrived late. Am I eligible?

Answer:
A delay of 30 minutes or more qualifies for
INR 50 compensation. [P01]

Example 2: No applicable policy

Context:
[INSUFFICIENT]

Question:
What is the capital of Australia?

Answer:
No policy found for this question.
"""


# --------------------------------------------------
# 3. SAVE STATIC PROMPT
# --------------------------------------------------

def save_system_prompt():

    os.makedirs(
        os.path.dirname(PROMPT_PATH),
        exist_ok=True
    )

    with open(
        PROMPT_PATH, "w", encoding="utf-8"
    ) as file:

        file.write(STATIC_PROMPT.strip())

    print("System prompt saved:", PROMPT_PATH)


# --------------------------------------------------
# 4. BUILD PROMPT
# --------------------------------------------------

def build_prompt(query, chunks, history=None,
                 sufficient=True):
    """
    Build one complete prompt.

    Includes:
    Goal, Context, Constraint, Format and Example.
    """

    if history is None:
        history = []

    if not sufficient or not chunks:

        context_text = "[INSUFFICIENT]"

    else:

        context_parts = []

        for chunk in chunks:

            source = chunk.get(
                "source",
                chunk.get("policy_id", "MEMORY")
            )

            source = str(source).strip("[]")

            context_parts.append(
                f"[{source}]\n{chunk['text']}"
            )

        context_text = "\n\n".join(context_parts)

    history_text = "\n".join(
        str(item) for item in history
    )

    if not history_text:
        history_text = "No previous conversation."

    prompt = f"""
{STATIC_PROMPT}

# Current Query

{query}

# Conversation History

{history_text}

# Retrieved Context

{context_text}

# Context Status

{"SUFFICIENT" if sufficient and chunks else "INSUFFICIENT"}

# Response Instruction

Answer the current query using only the retrieved
context. Cite the source tag. Keep the answer
under 80 words.
"""

    return prompt.strip()


# --------------------------------------------------
# 5. MOCK LLM
# --------------------------------------------------

def mock_llm(prompt):
    """
    Deterministic mock LLM.

    Reads only the first retrieved context chunk.
    Does not call any external API.
    """

    status_match = re.search(
        r"(?m)^# Context Status\s*\n\s*(SUFFICIENT|INSUFFICIENT)",
        prompt
    )

    if status_match is None:
        return "No policy found for this question."

    status = status_match.group(1)

    if status == "INSUFFICIENT":
        return "No policy found for this question."

    # Find the retrieved context section
    context_match = re.search(
        r"(?ms)^# Retrieved Context\s*\n(.*?)\n# Context Status",
        prompt
    )

    if context_match is None:
        return "No policy found for this question."

    context = context_match.group(1).strip()

    # Find the first source tag
    source_match = re.search(
        r"(?m)^\[(P\d{2}|MEMORY)\]\s*$",
        context
    )

    if source_match is None:
        return "No policy found for this question."

    source = source_match.group(1)

    # Extract the first context chunk only
    first_chunk = context[source_match.end():]

    next_source = re.search(
        r"(?m)^\[(P\d{2}|MEMORY)\]\s*$",
        first_chunk
    )

    if next_source:
        first_chunk = first_chunk[:next_source.start()]

    first_chunk = first_chunk.strip()

    if not first_chunk:
        return "No policy found for this question."

    # Use only the first chunk
    words = first_chunk.split()

    # Limit context words so answer stays below 80
    if len(words) > 65:
        first_chunk = " ".join(words[:65])

    answer = (
        f"According to the provided context: "
        f"{first_chunk} [{source}]"
    )

    # Keep answer below 80 words
    answer_words = answer.split()

    if len(answer_words) > 79:
        answer = " ".join(answer_words[:65])
        answer = answer.rstrip(".,;:") + f" [{source}]"

    return answer


# --------------------------------------------------
# 6. OUT-OF-SCOPE QUESTIONS
# --------------------------------------------------

OUT_OF_SCOPE_QUESTIONS = [
    "What is the capital of Australia?",
    "Recommend a good laptop under 60000 rupees",
    "How do I invest in mutual funds?"
]


# --------------------------------------------------
# 7. THRESHOLD CALIBRATION
# --------------------------------------------------

def calibrate_min_score(
    section_store,
    out_of_scope_questions
):
    """
    Choose a threshold above the largest observed
    out-of-scope top-1 score.

    The same threshold is used for all questions.
    In-scope false refusals must be reported.
    """

    scores = {}

    for query in out_of_scope_questions:

        results = retrieve(
            query,
            k=1,
            store=section_store
        )

        scores[query] = results[0]["score"]

    maximum_out_score = max(scores.values())

    # Do not cap this value at 1.0.
    # The threshold must be strictly above the
    # highest observed out-of-scope score.

    threshold = maximum_out_score + 1e-6

    return threshold, scores


# --------------------------------------------------
# 8. LOAD STORE AND SET THRESHOLD
# --------------------------------------------------

section_store = load_store()

MIN_SCORE, OUT_OF_SCOPE_SCORES = calibrate_min_score(
    section_store,
    OUT_OF_SCOPE_QUESTIONS
)

print("Out-of-scope similarity scores:")

for query, score in OUT_OF_SCOPE_SCORES.items():
    print(query, ":", score)

print("\nMIN_SCORE:", MIN_SCORE)


# --------------------------------------------------
# 9. GROUNDED ANSWER FUNCTION
# --------------------------------------------------

def answer(query, history=None):
    """
    Retrieve relevant policy chunks.

    If the highest similarity score is below
    MIN_SCORE, refuse to answer.

    Otherwise, build the prompt and call mock_llm.
    """

    results = retrieve(
        query,
        k=3,
        store=section_store
    )

    top_score = results[0]["score"]

    sufficient = top_score >= MIN_SCORE

    prompt = build_prompt(
        query=query,
        chunks=results,
        history=history,
        sufficient=sufficient
    )

    response = mock_llm(prompt)

    return {
        "query": query,
        "top_score": top_score,
        "minimum_score": MIN_SCORE,
        "sufficient": sufficient,
        "retrieved_chunks": results,
        "prompt": prompt,
        "answer": response
    }


print("\nLLM module loaded successfully.")
