import json
import os
from dotenv import load_dotenv

load_dotenv()

def compute_avg_rating(paper):
    ratings = []
    for review in paper.get("reviews", []):
        rating = review.get("scores", {}).get("rating")
        if isinstance(rating, (int, float)):
            ratings.append(rating)
    return sum(ratings) / len(ratings) if ratings else 0

with open(os.getenv("SOURCE_JSON_FILE"), 'r') as f:
    data = json.load(f)

paper_ratings = [ {"id": paper["id"],"title": paper["title"], "decision": paper["decision"], "average_rating": round(compute_avg_rating(paper), 2), "ratings": paper.get("reviews", [])} for paper in data ]

paper_ratings.sort(key=lambda x: x["average_rating"], reverse=True)

with open(os.getenv("SORTED_OUTPUT_FILE"), 'w') as f:
    json.dump(paper_ratings, f, indent=2)
