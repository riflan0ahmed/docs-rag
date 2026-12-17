import numpy as np
from pathlib import Path
import json, sys
from embed import embed_texts 

def cosine(a, b):
    """How close the directions of a and b are: 1 same, 0 unrelated, -1 opposite."""
    dot = np.dot(a, b)               # multiply matching numbers, then add them up
    length_a = np.linalg.norm(a)     # length of a: square root of the sum of squares
    length_b = np.linalg.norm(b)     # length of b

    # Dividing by both lengths leaves only the angle, not how long the arrows are.
    return dot / (length_a * length_b)

def embed_query(question):
    text = f"task: search result | query: {question}"                 
    return embed_texts([text])[0]    

if __name__ == "__main__":
    # Check first, then read: sys.argv[1] only exists if a question was given.
    if len(sys.argv) < 2:
        raise SystemExit('Usage: python search.py "your question"')
    question = sys.argv[1]

    # Load the chunks and their vectors from the cache (no API call).
    chunks = json.loads(Path("chunks.json").read_text(encoding="utf-8"))

    # Embed the question (one API call).
    query_vector = embed_query(question)

    # Step 1: score every chunk, keeping each score next to its chunk.
    scored = []
    for chunk in chunks:
        score = cosine(query_vector, chunk["vector"])
        scored.append((score, chunk))

    # Step 2: highest score first. Compare only the score, never the dicts.
    scored.sort(key=lambda item: item[0], reverse=True)

    # Steps 3 and 4: print the top 3.
    print(f"Question: {question}\n")
    for score, chunk in scored[:3]:
        preview = chunk["text"][:150].replace("\n", " ")
        print(f"{score:.3f}  {chunk['heading']}")
        print(f"       {preview}\n")
