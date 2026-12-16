import json
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from sections import chunk_markdown

# --- Setup -------------------------------------------------------------------

load_dotenv()          # reads GEMINI_API_KEY from .env, like in ask.py

MODEL = "gemini-embedding-2"   # the Gemini embedding model
DIMENSIONS = 768               # numbers per vector: smaller is faster and cheaper to store

client = genai.Client()   # picks up GEMINI_API_KEY from the environment


def embed_texts(texts, batch_size=20):
    """Return one vector per text, in the same order as texts."""
    vectors = []

    # Step 1: walk through the texts in groups of batch_size.
    # i goes 0, 20, 40, ... so each slice is the next group.
    # Batches mean fewer requests than one per text, and stay under the
    # per-request token limit that sending everything at once could pass.
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]

        # Step 2: wrap each text in its own Content.
        # One Content per text, so each text gets its own vector.
        contents = [types.Content(parts=[types.Part(text=t)]) for t in batch]

        # Step 3: one API call for the whole batch, asking for 768-number vectors.
        result = client.models.embed_content(
            model=MODEL,
            contents=contents,
            config=types.EmbedContentConfig(output_dimensionality=DIMENSIONS),
        )

        # Step 4: keep this batch's vectors before the next batch replaces result.
        # e.values is the list of numbers for one text.
        for e in result.embeddings:
            vectors.append(e.values)

    # Step 5: check the counts match.
    # Vector i must belong to text i. If the counts differ, pairing them
    # later would silently attach vectors to the wrong chunks.
    assert len(vectors) == len(texts), f"{len(vectors)} vectors for {len(texts)} texts"
    return vectors


def document_text(chunk):
    """The text we embed for a chunk: the heading gives short chunks their meaning."""
    # Documents use the format "title: ... | text: ...". Questions use a different
    # one ("task: search result | query: ..."), see search.py in Step 4.
    return f"title: {chunk['heading']} | text: {chunk['text']}"


# Runs only with `python embed.py`, not when another file imports embed_texts.
if __name__ == "__main__":
    # Step 1: pick the file.
    # Use the file path given on the command line, or notes.md by default.
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/notes.md")
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    # Step 2: read it.
    text = path.read_text(encoding="utf-8")   # one string: the whole file

    # Step 3: split it into chunks of up to 800 characters, each with its heading.
    chunks = chunk_markdown(text)              # list of {"heading", "text"}
    print(len(chunks), "chunks")

    # Step 4: turn each chunk into the string we embed, then embed them all.
    # Pass this list, never the raw file string: slicing a string gives
    # single characters, which would mean one request per pair of letters.
    docs = [document_text(c) for c in chunks]  # list of strings, one per chunk
    vecs = embed_texts(docs)
    print(len(vecs), len(vecs[0]))             # expect: 25 768

    # Step 5: save each chunk together with its vector, so later steps
    # load them from chunks.json instead of calling the API again.
    # zip pairs chunk 1 with vector 1, chunk 2 with vector 2, and so on.
    for c, v in zip(chunks, vecs):
        c["vector"] = v
    Path("chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print("saved chunks.json")
