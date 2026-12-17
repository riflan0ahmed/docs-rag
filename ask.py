import argparse
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = "gemini-3.8-flash"

INSTRUCTION = "Answer only from the document. If the answer is not there, say you don't know."

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY is missing. Check your .env file.")

parser = argparse.ArgumentParser(description="Ask a question about a text file")
parser.add_argument("file_path", type=Path, help="Path to the text file")
parser.add_argument("question", type=str, help="Question to ask")
args = parser.parse_args()

if not args.file_path.is_file():
    raise SystemExit(f"File not found: {args.file_path}")

text = args.file_path.read_text(encoding="utf-8")

client = genai.Client(api_key=api_key)
response = client.interactions.create(
    model=MODEL,
    system_instruction=INSTRUCTION,
    # The tags show the model where the document starts and ends.
    input=f"<document>\n{text}\n</document>\n\nQuestion: {args.question}",
)

print(response.output_text)