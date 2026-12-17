# Docs RAG tutorial: Day 1

Day 1 has 4 steps: setup, first API call, read a text file, ask questions about it.
It uses the Gemini API, because it has a free tier that works without setting up billing.
Google's quickstart uses the `google-genai` package and the `gemini-3.8-flash` model.

## Step 1: Setup

1. Create the project:

   ```bash
   sudo apt install python3-venv python3-pip git
   mkdir docs-rag && cd docs-rag
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -U google-genai python-dotenv
   git init
   ```

   **Why a venv:** it keeps this project's packages separate from Ubuntu's Python. Later, it also makes
   Docker easier.
2. Get a key at aistudio.google.com/apikey.
3. Do this part yourself:
   - Create a `.env` file that holds `GEMINI_API_KEY`.
   - Create a `.gitignore` that excludes `.env` and `.venv`.

   **Why:** a key pushed to GitHub can be stolen and used by others.

> **Warning:** on the free tier, Google may use what you send to improve its products. Use only your personal
> project docs, not company or client files.

**Done when:** `git status` shows `.gitignore`, but not `.env` or `.venv`.

## Step 2: First API call

**Goal:** write `hello.py` that sends one question to Gemini and prints the answer.

**Tasks:**

1. Load `.env` with `python-dotenv`.
2. Create a `genai.Client()`.
3. Send a short prompt, such as "Explain RAG in one sentence."
4. Print the answer.

**Where to look:** the quickstart at ai.google.dev/gemini-api/docs/quickstart, Python tab. It showed
`client.interactions.create` with `gemini-3.8-flash`. Use whatever model name the quickstart shows today,
because this API has changed recently.

**Tips:**

- Make the first run `print(response)` to see the whole object, then pick out the text.
- Put the model name in a variable at the top of the file (`MODEL = "gemini-3.8-flash"`). You will change
  it more than once and want one place to edit.
- `genai.Client()` reads `GEMINI_API_KEY` by itself. Passing it explicitly is fine and easier to read.
- Fail early if the key is missing, and read the key from `.env`, never from the code.

**Why this step:** it proves the key, install and network all work before more parts are added. If something
breaks later, it isn't the basics.

**Done when:** `python hello.py` prints an answer.

## Step 3: Ask questions over one text file

**Goal:** `ask.py` reads a text file and answers a question using only that file.

**Tasks:**

1. Put one of your own project docs in `docs/notes.txt` (a README or notes from your own project, not
   company files).
2. In `ask.py`, take the file path and the question from the command line (`sys.argv` or `argparse`).
3. Build a prompt that has the instruction, the document, and the question.
4. The instruction must say: "Answer only from the document. If the answer is not there, say you don't
   know."
5. Print the answer.

Run it as:

```bash
python ask.py docs/notes.txt "your question"
```

**Why:** this is RAG without the "R". The whole document is pasted into the prompt. It works for small files.
Big docs are slow, expensive, and may not fit. That is why retrieval is needed, in the next days.

**Why the "only from the document" rule:** without it, the model fills gaps from its own memory and sounds
sure. This is called hallucination. Sources and this rule are the base of every RAG app.

**Test with two questions:**

- One whose answer is in the file.
- One whose answer is not in the file.

**Done when:** the first gets a correct answer and the second gets "I don't know."
