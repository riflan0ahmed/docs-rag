import sys


def chunk_text(text, size=800, overlap=100):
    # Check the inputs once, before any work.
    # If overlap >= size, start would never move forward and the loop would never end.
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")

    chunks = []   # the pieces we collect
    start = 0     # where the current chunk begins

    # Keep cutting chunks until start reaches the end of the text.
    while start < len(text):
        # The chunk ends size characters after it starts.
        end = start + size

        # Cut the piece out. Slicing past the end of the text is safe:
        # the last chunk is simply shorter.
        chunks.append(text[start:end])

        # This chunk reached the end of the text, so stop.
        # Without this, there could be one more chunk holding only
        # text this chunk already has.
        if end >= len(text):
            break

        # The next chunk starts overlap characters before this one ended,
        # so a sentence cut at the edge is still whole in one of them.
        start = end - overlap

    return chunks


# This part runs only when you run this file directly (python chunky.py),
# not when another file imports chunk_text.
if __name__ == "__main__":
    # Use the file path given on the command line, or docs/notes.txt by default.
    path = sys.argv[1] if len(sys.argv) > 1 else "docs/notes.txt"

    # Read the whole file as one string.
    with open(path, encoding="utf-8") as f:
        text = f.read()

    # Split it into chunks and show how many we got.
    chunks = chunk_text(text)
    print("chunks:", len(chunks))

    # Print the first 3 chunks with their length, to see where the cuts fall.
    for i, c in enumerate(chunks[:3]):
        print(f"--- chunk {i} ({len(c)} chars) ---")
        print(c)