import json
import requests
from google import genai
from google.genai import types
import re
import time
import os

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
def call_gemini(prompt: str, pdf_data: bytes, client, attempt: int = 1, max_attempts: int = 3) -> int:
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

        config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_budget=-1,
            ),
        )

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=contents,
            config=config,
        )

        content = response.text.strip() if response.text else ""
        print("Gemini Response:", content)

        if re.fullmatch(r"\d+", content):
            return int(content)
        else:
            print("❌ Response is not a pure number.")

            if attempt <= max_attempts:
                print("🔁 Retrying Gemini call...")
                return call_gemini(prompt, pdf_data, client, attempt=attempt + 1, max_attempts=max_attempts)
            else:
                print("❌ Maximum retry attempts reached.")
                return -1

    except Exception as e:
        print(f"Error calling Gemini: {e}")
        time.sleep(120)
        return call_gemini(prompt, pdf_data, client, attempt=attempt, max_attempts=max_attempts)

# Save result to file
def save_result_to_file(result: dict[str, object], filepath: str) -> None:
    with open(filepath, "a") as f:
        json.dump(result, f)
        f.write("\n")

output_path = "iclr2024_reviews.json"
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

ids = extract_paper_ids(os.getenv("SORTED_OUTPUT_FILE"))
print(f"Extracted {len(ids)} paper IDs from JSON file.")

for paper_id in ids[::50]:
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

        # Evaluate using each prompt
        for i, prompt in enumerate(PROMPTS, start=1):
            score = call_gemini(prompt, pdf_data, client)
            scores.append(score)
            print(f"🧠 Prompt {i}: Score = {score}")

        result = call_gemini("Please rate this paper.", pdf_data, client)
        print(f"✅ Evaluation result for {paper_id}: {result}")
        save_result_to_file(result, output_path)
        
    except Exception as e:
        print(f"❌ Error processing {paper_id}: {e}")