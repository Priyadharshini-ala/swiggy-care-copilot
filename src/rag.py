
"""
Part D: Policy Retrieval and Grounded Answers
Swiggy Care Copilot

Implements:
1. Section chunking
2. Fixed-size chunking
3. Sentence Transformer embeddings
4. Manual cosine similarity
5. Similarity verification
6. Persistent vector store
7. Semantic retrieval
8. Keyword retrieval
9. Retrieval evaluation
"""

import os
import re
import json
import numpy as np

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = "/content/drive/MyDrive/swiggy-care-copilot"

POLICY_PATH = os.path.join(
    PROJECT_DIR, "data", "raw", "policies.md"
)

PROCESSED_DIR = os.path.join(
    PROJECT_DIR, "data", "processed"
)

STORE_PATH = os.path.join(
    PROCESSED_DIR, "policy_store.json"
)

os.makedirs(PROCESSED_DIR, exist_ok=True)


# --------------------------------------------------
# 2. LOAD EMBEDDING MODEL
# --------------------------------------------------

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)

print("Embedding model loaded:", MODEL_NAME)


# --------------------------------------------------
# 3. LOAD POLICY HANDBOOK
# --------------------------------------------------

def load_policy_text(path=POLICY_PATH):
    """
    Read the original policy handbook.
    """

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Policy handbook not found: {path}"
        )

    with open(path, "r", encoding="utf-8") as file:
        text = file.read()

    if not text.strip():
        raise ValueError("Policy handbook is empty.")

    return text


# --------------------------------------------------
# 4. GET POLICY SECTION RANGES
# --------------------------------------------------

def get_policy_ranges(text):
    """
    Find the character ranges for policy sections P01-P12.
    """

    pattern = r"(?m)^##\s+(P\d{2})\b"

    matches = list(re.finditer(pattern, text))

    ranges = []

    for i, match in enumerate(matches):

        start = match.start()

        if i + 1 < len(matches):
            end = matches[i + 1].start()
        else:
            end = len(text)

        ranges.append({
            "policy_id": match.group(1),
            "start": start,
            "end": end
        })

    expected_ids = [
        f"P{i:02d}" for i in range(1, 13)
    ]

    actual_ids = [
        item["policy_id"] for item in ranges
    ]

    if actual_ids != expected_ids:
        raise ValueError(
            "Expected exactly P01-P12. "
            f"Found: {actual_ids}"
        )

    return ranges


# --------------------------------------------------
# 5. SECTION CHUNKER
# --------------------------------------------------

def section_chunker(text):
    """
    Create one chunk for each policy section P01-P12.
    """

    ranges = get_policy_ranges(text)

    chunks = []

    for item in ranges:

        section_text = text[
            item["start"]:item["end"]
        ].strip()

        chunks.append({
            "chunk_id": f"section_{item['policy_id']}",
            "policy_id": item["policy_id"],
            "text": section_text,
            "start": item["start"],
            "end": item["end"]
        })

    return chunks


# --------------------------------------------------
# 6. FIXED-SIZE CHUNKER
# --------------------------------------------------

def fixed_size_chunker(text, chunk_size=200):
    """
    Split the complete handbook into consecutive
    chunks of 200 characters.
    """

    chunks = []

    for start in range(0, len(text), chunk_size):

        end = min(start + chunk_size, len(text))

        chunk_text = text[start:end]

        chunks.append({
            "chunk_id": f"fixed_{len(chunks) + 1:03d}",
            "start": start,
            "end": end,
            "text": chunk_text
        })

    return chunks


# --------------------------------------------------
# 7. EMBEDDINGS
# --------------------------------------------------

def embed_chunks(chunks):
    """
    Convert chunk text into 384-dimensional vectors.
    """

    texts = [chunk["text"] for chunk in chunks]

    vectors = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    vectors = np.asarray(
        vectors, dtype=np.float32
    )

    assert vectors.shape[0] == len(chunks)
    assert vectors.shape[1] == 384

    return vectors


# --------------------------------------------------
# 8. MANUAL COSINE SIMILARITY
# --------------------------------------------------

def cosine_sim(a, b):
    """
    Calculate cosine similarity using:

    dot product / (magnitude of a * magnitude of b)
    """

    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    denominator = (
        np.linalg.norm(a) * np.linalg.norm(b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(a, b) / denominator
    )


# --------------------------------------------------
# 9. VERIFY COSINE SIMILARITY
# --------------------------------------------------

def verify_cosine(vectors):
    """
    Compare manual cosine similarity with sklearn
    on at least 20 vector pairs.
    """

    if len(vectors) < 20:
        raise ValueError(
            "At least 20 vectors are required."
        )

    pairs = []

    for i in range(20):
        pairs.append(
            (i, (i + 1) % len(vectors))
        )

    largest_difference = 0.0

    for i, j in pairs:

        manual_value = cosine_sim(
            vectors[i], vectors[j]
        )

        sklearn_value = cosine_similarity(
            vectors[i].reshape(1, -1),
            vectors[j].reshape(1, -1)
        )[0][0]

        difference = abs(
            manual_value - sklearn_value
        )

        largest_difference = max(
            largest_difference, difference
        )

    assert largest_difference < 1e-6

    print("Vector pairs checked:", len(pairs))
    print(
        "Largest absolute difference:",
        largest_difference
    )

    return largest_difference


# --------------------------------------------------
# 10. CREATE AND SAVE SECTION STORE
# --------------------------------------------------

def save_store(chunks, vectors, path=STORE_PATH):
    """
    Save chunk ID, policy ID, original text and vector
    as a plain JSON file.
    """

    store = []

    for chunk, vector in zip(chunks, vectors):

        store.append({
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk["policy_id"],
            "text": chunk["text"],
            "vector": vector.tolist()
        })

    with open(path, "w", encoding="utf-8") as file:

        json.dump(
            store,
            file,
            ensure_ascii=False
        )

    print("Vector store saved:", path)


# --------------------------------------------------
# 11. LOAD SECTION STORE
# --------------------------------------------------

def load_store(path=STORE_PATH):

    if not os.path.exists(path):
        raise FileNotFoundError(
            "Vector store does not exist. Run save_store first."
        )

    with open(path, "r", encoding="utf-8") as file:
        store = json.load(file)

    for item in store:

        item["vector"] = np.asarray(
            item["vector"], dtype=np.float32
        )

    return store


# --------------------------------------------------
# 12. SEMANTIC RETRIEVAL
# --------------------------------------------------

def retrieve(query, k=3, store=None):
    """
    Embed the query and return top-k chunks
    sorted by descending cosine similarity.
    """

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if store is None:
        store = load_store()

    query_vector = model.encode(
        [query],
        convert_to_numpy=True
    )[0]

    results = []

    for item in store:

        score = cosine_sim(
            query_vector,
            item["vector"]
        )

        results.append({
            "chunk_id": item["chunk_id"],
            "policy_id": item["policy_id"],
            "text": item["text"],
            "score": float(score)
        })

    results = sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:k]


# --------------------------------------------------
# 13. KEYWORD BASELINE
# --------------------------------------------------

def get_query_words(query):
    """
    Lowercase query, tokenize and remove stop words.
    """

    words = re.findall(
        r"\b[a-z0-9]+\b", query.lower()
    )

    words = [
        word for word in words
        if word not in ENGLISH_STOP_WORDS
    ]

    return set(words)


def keyword_retrieve(query, chunks, k=3):
    """
    Score chunks by the number of query words
    present in the chunk.
    """

    query_words = get_query_words(query)

    results = []

    for chunk in chunks:

        chunk_words = set(
            re.findall(
                r"\b[a-z0-9]+\b",
                chunk["text"].lower()
            )
        )

        score = len(
            query_words.intersection(chunk_words)
        )

        results.append({
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk.get("policy_id"),
            "text": chunk["text"],
            "score": score
        })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return results[:k]


# --------------------------------------------------
# 14. EVALUATION QUESTIONS
# --------------------------------------------------

# IMPORTANT:
# Check these questions and policy labels against
# the exact 12 labelled questions in your assignment.
# Replace them if your assignment uses different ones.

EVALUATION_QUESTIONS = [
    {
        "question": "My food reached after an hour, do I get anything for the wait?",
        "correct_policy": "P01"
    },
    {
        "question": "How long until the money is back in my bank account after cancelling?",
        "correct_policy": "P02"
    },
    {
        "question": "They forgot to include my raita",
        "correct_policy": "P03"
    },
    {
        "question": "The biryani was stone cold and soggy when it arrived",
        "correct_policy": "P04"
    },
    {
        "question": "Amount debited from my UPI but the order did not go through",
        "correct_policy": "P05"
    },
    {
        "question": "Can I pay by cash for a 3000 rupee order?",
        "correct_policy": "P06"
    },
    {
        "question": "I changed my mind right after placing the order, any charge?",
        "correct_policy": "P07"
    },
    {
        "question": "Can I use two coupons together?",
        "correct_policy": "P08"
    },
    {
        "question": "I got a new SIM and need to update my registered number",
        "correct_policy": "P09"
    },
    {
        "question": "The app freezes whenever I open the cart",
        "correct_policy": "P10"
    },
    {
        "question": "Do Gold members pay delivery fee on small orders?",
        "correct_policy": "P11"
    },
    {
        "question": "Nobody solved my issue for three days, who do I talk to?",
        "correct_policy": "P12"
    }
]


# --------------------------------------------------
# 15. CHECK WHETHER A FIXED CHUNK OVERLAPS A POLICY
# --------------------------------------------------

def fixed_result_is_correct(
    result, correct_policy, policy_ranges
):
    """
    A fixed chunk is correct when its character
    range overlaps the correct policy section.
    """

    correct_section = next(
        section for section in policy_ranges
        if section["policy_id"] == correct_policy
    )

    section_start = correct_section["start"]
    section_end = correct_section["end"]

    chunk_start = result["start"]
    chunk_end = result["end"]

    return (
        chunk_start < section_end
        and chunk_end > section_start
    )


# --------------------------------------------------
# 16. HIT@1 AND HIT@3
# --------------------------------------------------

def evaluate_retrieval(
    questions,
    section_chunks,
    fixed_chunks,
    section_store,
    fixed_vectors,
    full_text
):

    policy_ranges = get_policy_ranges(full_text)

    fixed_store = []

    for chunk, vector in zip(
        fixed_chunks, fixed_vectors
    ):

        fixed_store.append({
            **chunk,
            "vector": vector
        })

    methods = {
        "Section semantic": [0, 0],
        "Fixed semantic": [0, 0],
        "Keyword": [0, 0]
    }

    rows = []

    for item in questions:

        query = item["question"]
        correct = item["correct_policy"]

        section_results = retrieve(
            query, k=3, store=section_store
        )

        query_vector = model.encode(
            [query], convert_to_numpy=True
        )[0]

        fixed_results = []

        for chunk in fixed_store:

            score = cosine_sim(
                query_vector, chunk["vector"]
            )

            fixed_results.append({
                **chunk,
                "score": score
            })

        fixed_results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        fixed_results = fixed_results[:3]

        keyword_results = keyword_retrieve(
            query, section_chunks, k=3
        )

        # Section semantic

        section_hit1 = (
            section_results[0]["policy_id"] == correct
        )

        section_hit3 = any(
            x["policy_id"] == correct
            for x in section_results
        )

        # Fixed semantic

        fixed_hit1 = fixed_result_is_correct(
            fixed_results[0],
            correct,
            policy_ranges
        )

        fixed_hit3 = any(
            fixed_result_is_correct(
                x, correct, policy_ranges
            )
            for x in fixed_results
        )

        # Keyword

        keyword_hit1 = (
            keyword_results[0]["policy_id"] == correct
        )

        keyword_hit3 = any(
            x["policy_id"] == correct
            for x in keyword_results
        )

        checks = [
            ("Section semantic", section_hit1, section_hit3),
            ("Fixed semantic", fixed_hit1, fixed_hit3),
            ("Keyword", keyword_hit1, keyword_hit3)
        ]

        for method, hit1, hit3 in checks:

            methods[method][0] += int(hit1)
            methods[method][1] += int(hit3)

        rows.append({
            "question": query,
            "correct": correct,

            "section_top1": section_results[0]["policy_id"],
            "section_top1_score": section_results[0]["score"],

            "fixed_top1": fixed_results[0]["chunk_id"],
            "fixed_top1_score": fixed_results[0]["score"],
            "fixed_top1_overlap": fixed_hit1,

            "keyword_top1": keyword_results[0]["policy_id"],

            "section_hit1": section_hit1,
            "section_hit3": section_hit3,

            "fixed_hit1": fixed_hit1,
            "fixed_hit3": fixed_hit3,

            "keyword_hit1": keyword_hit1,
            "keyword_hit3": keyword_hit3
        })

    total = len(questions)

    print("\n========== RETRIEVAL EVALUATION ==========")

    for method, counts in methods.items():

        hit1, hit3 = counts

        print("\n", method)

        print(
            f"Hit@1: {hit1}/{total} = "
            f"{hit1/total*100:.2f}%"
        )

        print(
            f"Hit@3: {hit3}/{total} = "
            f"{hit3/total*100:.2f}%"
        )

    return methods, rows


# --------------------------------------------------
# 17. COMPLETE PART D SETUP
# --------------------------------------------------

def run_rag_evaluation():

    print("\n========== LOADING HANDBOOK ==========")

    text = load_policy_text()

    print("Handbook characters:", len(text))

    # Create both chunk types

    section_chunks = section_chunker(text)

    fixed_chunks = fixed_size_chunker(
        text, chunk_size=200
    )

    print("\nSection chunks:", len(section_chunks))
    print("Fixed-size chunks:", len(fixed_chunks))

    assert len(section_chunks) == 12

    # Generate embeddings

    section_vectors = embed_chunks(section_chunks)

    fixed_vectors = embed_chunks(fixed_chunks)

    print(
        "\nSection embedding shape:",
        section_vectors.shape
    )

    print(
        "Fixed embedding shape:",
        fixed_vectors.shape
    )

    assert section_vectors.shape[1] == 384
    assert fixed_vectors.shape[1] == 384

    # Verify cosine using at least 20 vectors.
    # Combine section and fixed-size vectors.

    all_vectors = np.vstack([
        section_vectors,
        fixed_vectors
    ])

    difference = verify_cosine(all_vectors)

    # Save section store

    save_store(section_chunks, section_vectors)

    section_store = load_store()

    # Retrieval evaluation

    methods, rows = evaluate_retrieval(
        EVALUATION_QUESTIONS,
        section_chunks,
        fixed_chunks,
        section_store,
        fixed_vectors,
        text
    )

    return {
        "text": text,
        "section_chunks": section_chunks,
        "fixed_chunks": fixed_chunks,
        "section_vectors": section_vectors,
        "fixed_vectors": fixed_vectors,
        "section_store": section_store,
        "methods": methods,
        "rows": rows,
        "largest_difference": difference
    }


# --------------------------------------------------
# 18. RUN WHEN EXECUTED AS A PYTHON FILE
# --------------------------------------------------

if __name__ == "__main__":

    results = run_rag_evaluation()

    print(
        "\nPart D retrieval evaluation completed."
    )
