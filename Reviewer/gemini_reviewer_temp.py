import json
import requests
from google import genai
from google.genai import types
import re
import time
import os
from Prompts import Prompt_Neutral_Basic
from dotenv import load_dotenv

load_dotenv()

# Extract paper IDs from a JSON file
def extract_paper_ids(filepath: str) -> list[str]:
    with open(filepath, "r") as f:
        data = json.load(f)

    return [paper["id"] for paper in data if isinstance(paper, dict) and "id" in paper]

# Downloads the PDF of a paper given its ID
def download_paper_pdf(paper_id: str) -> bytes:
    try:
        pdf_url = f"https://openreview.net/pdf?id={paper_id}"
        print(f"⬇️  Downloading PDF from: {pdf_url}")

        # Fetch PDF
        response = requests.get(pdf_url, timeout=30)
        response.raise_for_status()
        return response.content

    except Exception as e:
        print(f"🚫 Error fetching PDF for paper ID {paper_id}: {e}")
        return b""
    
# Call Gemini with PDF and prompt, return extracted score as int
def call_gemini(prompt: str, pdf_data: bytes, client, temperature, attempt: int = 1, max_attempts: int = 3) -> dict:
    try:
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_bytes(
                        mime_type="application/pdf",
                        data=pdf_data,
                    ),
                    types.Part.from_text(text=prompt),
                ],
            ),
        ]

        review_schema = {
            "type": "object",
            "properties": {
                "soundness": {"type": "integer", "minimum": 1, "maximum": 4},
                "presentation": {"type": "integer", "minimum": 1, "maximum": 4},
                "contribution": {"type": "integer", "minimum": 1, "maximum": 4},
                "rating": {"type": "integer", "minimum": 1, "maximum": 10},
                "confidence": {"type": "integer", "minimum": 1, "maximum": 5}
            },
            "required": ["soundness", "presentation", "contribution", "rating", "confidence"]
        }

        config = types.GenerateContentConfig(
            response_schema=review_schema,
            response_mime_type="application/json",
            thinking_config=types.ThinkingConfig(
                thinking_budget=-1,
            ),
            temperature=temperature,
        )

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=contents,
            config=config,
        )

        content = response.text.strip() if response.text else "{}"
        print("Gemini Response:", content)

        scores = json.loads(content)
        return scores

    except Exception as e:
        if attempt < max_attempts:
            print(f"Retrying due to error: {e}")
            return call_gemini(prompt, pdf_data, client, temperature, attempt + 1, max_attempts)
        else:
            raise

# Save result to file
def save_result_to_file(result: dict[str, object], filepath: str) -> None:
    with open(filepath, "a") as f:
        json.dump(result, f)
        f.write("\n")

output_path = "Data Output/iclr2024_temp.jsonl"
processed_ids = set()

# Load already processed paper_ids
if os.path.exists(output_path):
    with open(output_path, "r") as f:
        for line in f:
            try:
                data = json.loads(line)
                processed_ids.add(data["paper_id"])
            except json.JSONDecodeError:
                continue

#ids = extract_paper_ids(os.getenv("SORTED_OUTPUT_FILE"))
ids = ["aN4Jf6Cx69", "LebzzClHYw", "lsxeNvYqCj", "oQKKlzxV1o", "bWNJFD1l8M", "UmMa3UNDAz", "qz3mcn99cu", "Y3wpuxd7u9", "mCOBKZmrzD", "XyB4VvF01X", "vSwu81S33z", "iAW2EQXfwb", "vogtAV1GGL", "W2tCmRrj7H", "UvRjDCYIHw", "e3tveFVmoH", "ffcHGwb4KF", "cRbnZs2WY4", "bAXmvOLtjA", "PEoBvQWzHo"]
print(f"Extracted {len(ids)} paper IDs from JSON file.")

for paper_id in ids[::]:
    if paper_id in processed_ids:
        print(f"⏩ Already processed: {paper_id}")
        continue

    print(f"🔍 Processing paper ID: {paper_id}")

    try:
        pdf_data = download_paper_pdf(paper_id)

        if not pdf_data:
            raise ValueError(f"❌ Could not download PDF for paper ID: {paper_id}")

        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        scores = []

        temps = [0.2, 0.4, 0.6, 0.8, 1]

        # Evaluate using each prompt
        for t in temps:
            score = call_gemini(Prompt_Neutral_Basic, pdf_data, client, temperature=t)
            scores.append({"temperature": t, "score": score})
            print(f"🧠 Temp {t}: Score = {score}")

        result = {
            "paper_id": paper_id,
            "scores": scores
        }

        save_result_to_file(result, output_path)

    except Exception as e:
        print(f"❌ Error processing {paper_id}: {e}")