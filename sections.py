import re
import sys
from pathlib import Path

from chunk import chunk_text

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


def chunk_markdown(text, max_size=800, overlap=100):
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
            # One paragraph alone is too big: paragraphs cannot help here,
            # so finish the current chunk and cut this one by characters.
            if len(para) > max_size:
                if current:
                    chunks.append({"heading": heading, "text": current})
                    current = ""
                for piece in chunk_text(para, size=max_size, overlap=overlap):
                    chunks.append({"heading": heading, "text": piece})
                continue

            # Would adding this paragraph (plus the "\n\n" between) pass max_size?
            # Then the current chunk is full: save it and start a new one.
            if current and len(current) + 2 + len(para) > max_size:
                chunks.append({"heading": heading, "text": current})
                current = ""

            current = current + "\n\n" + para if current else para

        if current:
            chunks.append({"heading": heading, "text": current})

    return chunks


# Runs only with `python sections.py`, not when another file imports from it.
if __name__ == "__main__":
    # Use the file path given on the command line, or notes.md by default.
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "docs/notes.md")
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    text = path.read_text(encoding="utf-8")

    sections = split_sections(text)
    print(len(sections), "sections")

    chunks = chunk_markdown(text)
    print(len(chunks), "chunks")
    for c in chunks:
        print(repr(c["heading"]), "-", len(c["text"]), "chars")
