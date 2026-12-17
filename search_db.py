import os
import sys

import psycopg
from dotenv import load_dotenv
from pgvector import Vector
from pgvector.psycopg import register_vector

# Reuse the question embedding from Day 2. search.py's __main__ guard means
# importing it doesn't run a search.
from search import embed_query

load_dotenv()   # reads DATABASE_URL (and GEMINI_API_KEY) from .env

# <=> is pgvector's cosine DISTANCE: 0 = same direction, larger = further apart.
# ORDER BY the distance, smallest first, so the closest chunks come first.
# SELECT shows 1 - distance, which is cosine similarity: the same score as Day 2.
SQL = """
    SELECT heading, content, 1 - (embedding <=> %s) AS score
    FROM chunks
    ORDER BY embedding <=> %s
    LIMIT 3
"""

if __name__ == "__main__":
    # Step 1: read the question. Check first, then read sys.argv[1].
    if len(sys.argv) < 2:
        raise SystemExit('Usage: python search_db.py "your question"')
    question = sys.argv[1]

    url = os.getenv("DATABASE_URL")
    if not url:
        raise SystemExit("DATABASE_URL is missing. Check your .env file.")

    # Step 2: embed the question (one API call), and wrap it for Postgres.
    qv = Vector(embed_query(question))

    # Step 3: let the database score every chunk and return the top 3.
    with psycopg.connect(url) as conn:
        register_vector(conn)
        # Two %s in the SQL, so the same vector is passed twice.
        rows = conn.execute(SQL, (qv, qv)).fetchall()

    # Step 4: each row is a tuple (heading, content, score), in SELECT order.
    print(f"Question: {question}\n")
    for heading, content, score in rows:
        preview = content[:150].replace("\n", " ")
        print(f"{score:.3f}  {heading}  {preview}")
