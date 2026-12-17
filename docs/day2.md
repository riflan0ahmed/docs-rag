# Docs RAG tutorial: Day 2

## Step 1: Chunking

**Goal:** split the Book Park README into small pieces (chunks) in code.

**Why:** retrieval finds the best pieces for a question, so we need pieces.
One chunk should hold one idea. Too big and it carries noise. Too small and it loses meaning.

**Your task:** create `chunk.py` with a function `chunk_text(text, size=800, overlap=100)`.

- It splits the text into pieces of about `size` characters.
- Each piece starts `overlap` characters before the previous one ended.
- A `__main__` part reads `docs/book-park.md`, prints how many chunks you got, and prints the first 3.

**Why overlap:** a fact at the edge of a chunk would be cut in half.
Overlap keeps it whole in at least one chunk.

Write it yourself first. I'll review it.

**Done when:** it prints the chunk count, and you can point to one chunk that cuts a sentence in the middle.
We'll fix that in Step 2.

Paste your code and the output.

## Step 2: Split by structure

**Goal:** `chunk_markdown(text, max_size=800)` that cuts on headings and paragraphs, not on character counts.

**Why:** the README already has structure. A section like "## 3. Change before launch" is one idea.
Keeping it whole gives better search results, and we can show the heading as the source later in Week 1.

**Your task:**

- Split the text into sections at each line starting with `#`.
- If a section is longer than `max_size`, split it at blank lines (paragraphs).
  Join paragraphs together until the next one would pass `max_size`.
- Return a list of dicts: `{"heading": "...", "text": "..."}`. Every chunk of a section keeps that section's heading.
- Print the chunk count, and for each chunk print the heading and its length.

**Tips:**

- `text.split("\n\n")` gives paragraphs.
- Don't worry about one paragraph that is bigger than `max_size`. Allow it for now.
- Text before the first heading gets the heading `""`.

**Done when:** no chunk starts or ends in the middle of a word, and every chunk has a heading.

Write it yourself first. Paste your code and the output (counts and headings only, not full text).

## Step 3: Embeddings

**Goal:** turn every chunk into a vector (a list of numbers) with the Gemini embedding model.

**Why:** an embedding places text in a "meaning space". Texts with similar meaning get vectors that are close together.
So we can find chunks close to a question, even when they share no exact words.

Before you code, read the embeddings docs. The copy I could read (saved Nov 1) says:

- The latest model is `gemini-embedding-2`, with 3072 dimensions by default. It recommends 768, 1536 or 3072.
- You call it with `client.models.embed_content(model=..., contents=...)`. The vectors are in `result.embeddings`, and each has `.values`.
- For this model, `task_type` isn't supported. You write the task into the text instead:
  - Document: `title: {heading} | text: {text}` (this is where your headings pay off).
  - Question: `task: search result | query: {question}`.

My copy may be old, so check the page for the current model name before you use it.

**Your task:** create `embed.py` with `embed_texts(texts)` that returns a list of vectors.

- Use 768 dimensions.
  **Why:** smaller vectors are faster and cheaper to store, and pgvector handles them well on Day 3.
- Send chunks in small batches, not one by one, and not all at once.
  **Why:** fewer requests, and you stay under free-tier rate limits.
- Embed all chunks of the README. Print the number of vectors and the length of the first one.
- Save the chunks and vectors to `chunks.json`.
  **Why:** the API call costs time and quota. With a cache, you don't repeat it on every run.

**Done when:** it prints the number of vectors (same as the chunk count) and 768, and `chunks.json` exists.

Write it yourself first. Paste your code and the output. Do not paste the vectors.

## Step 4: Search in memory

**Goal:** `search.py "question"` prints the top 3 chunks for the question.

**Why:** this is the "R" in RAG. Instead of sending the whole README to the model, we send only the 3 best chunks.
This fixes the cost, speed and size problems from Day 1.

**Your task:**

1. Load `chunks.json`.
2. Embed the question. It uses a different format from documents: `task: search result | query: {question}`.
   Use the same model and 768 dimensions.
3. Compute cosine similarity between the question vector and every chunk vector.
   Cosine measures how close the directions of two vectors are: 1 means very similar, near 0 means unrelated.
4. Print the top 3: the score, the heading, and the first 150 characters of the text.

**Tips:**

- `pip install numpy`. With numpy, the dot product of two vectors divided by the product of their lengths gives cosine.
- Reuse `embed_texts` from `embed.py` for the question, and add your own small `embed_query` wrapper.
- Do not call the API for the chunks again. They come from the cache.

**Test with 3 questions:**

- "Which Node version is needed?"
- "How do orders reach the shop owner?"
- "Which payment gateway does the shop use?" (not in the doc)

**Done when:** the first two questions show a sensible chunk at position 1.
For the third, look at the top score and compare it with the other two. We'll use that on Day 3.

Write it yourself first. Paste your code and the output.
