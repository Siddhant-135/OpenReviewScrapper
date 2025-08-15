import openreview
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = openreview.api.OpenReviewClient(
    baseurl="https://api2.openreview.net",
    username=os.getenv("OPEN_REVIEW_USERNAME"),
    password=os.getenv("OPEN_REVIEW_PASSWORD")
    )

# Get papers by venue
def get_papers_by_venue(venue_id):
    notes = openreview.tools.iterget_notes(client, invitation = venue_id)
    papers = []
    for note in notes:
        papers.append(note)

    return papers

# Get paper data including reviews and decisions
def get_paper_data(paper_id):
    note = client.get_note(paper_id)    # Get paper's main details
    reply_notes = client.get_notes(forum = paper_id, replyto = paper_id)    # Get all replies to the paper
    review = {"decision": None, "reviews": []}

    for reply in reply_notes:   # Iterate through all replies
        if reply.content.get("title", {}).get("value", "") == "Paper Decision":     # Check if it's a decision
            review["decision"] = reply.content.get("decision", {}).get("value", "")

        else:
            review_data = {"scores": {}}

            for field, value_obj in reply.content.items():
                if isinstance(value_obj, dict) and "value" in value_obj:
                    if isinstance(value_obj["value"], (int, float)):
                        review_data["scores"][field] = value_obj["value"]

            if review_data["scores"]:
                review["reviews"].append(review_data)

    return {
        "id": note.id,
        "title": note.content.get("title", {}).get("value", ""),
        "decision": review["decision"],
        "reviews": review["reviews"]
    }

venue_id = os.getenv("VENUE_ID")
papers = get_papers_by_venue(venue_id)

papers = papers[:1]

print(f"Processing {len(papers)} papers...")

all_data = []
for i, paper in enumerate(papers):
    try:
        paper_data = get_paper_data(paper.id)
        all_data.append(paper_data)
        print(f"[{i+1}/{len(papers)}] Collected data for paper: {paper_data['title']}")
    except Exception as e:
        print(f"Failed to fetch data for paper ID {paper.id}: {e}")

with open(os.getenv("OUTPUT_FILE"), "w") as f:
    json.dump(all_data, f, indent=2)

print("Done.")