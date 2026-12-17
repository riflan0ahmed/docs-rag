import os
import json
import psycopg
from dotenv import load_dotenv
from pgvector import Vector
from pgvector.psycopg import register_vector
from pathlib import Path

load_dotenv()   # reads DATABASE_URL from .env

# The file chunks.json was built from: embed.py reads docs/notes.txt by default.
SOURCE = "docs/notes.txt"

# Chunks and vectors that embed.py saved: a list of {"heading", "text", "vector"}.
chunks = json.loads(Path("chunks.json").read_text(encoding="utf-8"))

# Fail early with a clear message. Without this, psycopg would try a default
# local connection and give a confusing error about a user or socket.
url = os.getenv("DATABASE_URL")
if not url:
    raise SystemExit("DATABASE_URL is missing. Check your .env file.")

# `with` closes the connection when the block ends, so all database work
# goes inside it. It also commits at the end if nothing failed.
with psycopg.connect(url) as conn:
    # Step 1: turn pgvector on in this database. IF NOT EXISTS makes it safe to
    # run every time. It must come first: the steps below need the vector type.
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Step 2: teach psycopg the vector type, so Python lists go in and out as vectors.
    register_vector(conn)

    # Step 3: the table. One row per chunk, its text and vector side by side.
    # IF NOT EXISTS skips this when the table is already there (a second run).
    # vector(768) makes Postgres reject a vector of any other length.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id         bigserial PRIMARY KEY,
            source     text,
            heading    text,
            content    text,
            embedding  vector(768)
        )
    """)

    # Step 4: empty it, so loading again later doesn't make duplicates.
    # Comes after CREATE TABLE: on the first run the table must exist first.
    conn.execute("TRUNCATE chunks")

    # Step 5: one row per chunk. %s placeholders send the values separately
    # from the SQL, so a quote in a heading can't break the query.
    # The values are in the same order as the columns; the chunk's "text"
    # goes into the "content" column. Vector() makes the list a pgvector vector.
    for chunk in chunks:
        conn.execute(
            "INSERT INTO chunks (source, heading, content, embedding) VALUES (%s, %s, %s, %s)",
            (SOURCE, chunk["heading"], chunk["text"], Vector(chunk["vector"])),
        )

    # Step 6: save the TRUNCATE and all inserts.
    conn.commit()

    # Step 7: check. fetchone() gives a tuple like (20,), so [0] takes the number.
    count = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    print(f"{count} rows")
