import re
import sys
from pathlib import Path

from chunky import chunk_text

# A Markdown heading: 1 to 6 "#" followed by a space, e.g. "## Deploy".
# "#hashtag" or "#######" do not match.
HEADING = re.compile(r"#{1,6} ")


def split_sections(text):
    sections = []
    heading = ""        # text before the first heading gets an empty heading
    current = []        # body lines of the section being built
    in_code = False     # inside a ``` fenced code block?

    def save():
        # Join the body lines and trim blank lines at both ends.
        body = "\n".join(current).strip()
        # Skip sections with no text, so callers never get an empty one.
        if body:
            sections.append({"heading": heading, "text": body})

    for line in text.split("\n"):
        # A ``` line opens or closes a code block. Inside one, a line like
        # "# install deps" is a code comment, not a heading.
        if line.startswith("```"):
            in_code = not in_code

        if not in_code and HEADING.match(line):
            save()            # finish the previous section
            heading = line    # the heading is kept apart from the text
            current = []      # start collecting the new section's body
        else:
            current.append(line)

    save()                    # the last section has no heading after it
    return sections


def merge_small(chunks, min_size=200):
    """Join every chunk shorter than min_size to the chunk after it.

    Tiny chunks have little meaning, so they search badly. A merged chunk can
    be a bit longer than max_size. That is fine.
    """
    merged = []
    pending = None   # a tiny chunk waiting to join the next one

    for c in chunks:
        if pending:
            # Keep both headings, so the merged chunk is not mislabeled
            # with only the second one.
            heading = c["heading"]
            if pending["heading"] and pending["heading"] != c["heading"]:
                heading = pending["heading"] + " / " + c["heading"]
            c = {"heading": heading, "text": pending["text"] + "\n\n" + c["text"]}
            pending = None

        if len(c["text"]) < min_size:
            pending = c
        else:
            merged.append(c)

    # A tiny chunk at the very end has no next chunk: add it to the previous one.
    if pending:
        if merged:
            last = merged[-1]
            merged[-1] = {"heading": last["heading"],
                          "text": last["text"] + "\n\n" + pending["text"]}
        else:
            merged.append(pending)

    return merged


def chunk_markdown(text, max_size=800, overlap=100, min_size=200):
    chunks = []

    for section in split_sections(text):
        heading = section["heading"]

        # Small enough already: the whole section is one chunk.
        if len(section["text"]) <= max_size:
            chunks.append(section)
            continue

        # Too big: pack whole paragraphs into chunks of up to max_size.
        paragraphs = [p.strip() for p in section["text"].split("\n\n") if p.strip()]
        current = ""

        for para in paragraphs:
            # One paragraph alone is too big: cut it by characters.
            if len(para) > max_size:
                if current:
                    chunks.append({"heading": heading, "text": current})
                    current = ""
                for piece in chunk_text(para, size=max_size, overlap=overlap):
                    chunks.append({"heading": heading, "text": piece})
                continue

            # Adding this paragraph (plus the "\n\n" between) would pass max_size:
            # the current chunk is full, so save it and start a new one.
            if current and len(current) + 2 + len(para) > max_size:
                chunks.append({"heading": heading, "text": current})
                current = ""

            current = current + "\n\n" + para if current else para

        if current:
            chunks.append({"heading": heading, "text": current})

    # Last step: merge any chunk that is too small to stand alone.
    return merge_small(chunks, min_size)


# Runs only with `python sections.py`, not when another file imports from it.
if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/notes.txt")
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    chunks = chunk_markdown(path.read_text(encoding="utf-8"))
    print(len(chunks), "chunks")
    print("shortest:", min(len(c["text"]) for c in chunks), "chars")
    print("longest: ", max(len(c["text"]) for c in chunks), "chars")
    for c in chunks:
        print(repr(c["heading"]), "-", len(c["text"]), "chars")