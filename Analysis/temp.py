import json
import jsonlines
import matplotlib.pyplot as plt

# ---- Load JSONL file ----
jsonl_file = "Data Output/iclr2024_temp.jsonl"  # replace with your jsonl filename
ratings_data = {}
with jsonlines.open(jsonl_file) as reader:
    for obj in reader:
        paper_id = obj["paper_id"]
        ratings_data[paper_id] = {s["temperature"]: s["score"]["rating"] for s in obj["scores"]}

# ---- Load JSON file ----
json_file = "Data Input/Data/iclr2024_sorted_reviews.json"  # replace with your json filename
with open(json_file, "r") as f:
    meta_data = json.load(f)

avg_ratings = {paper["id"]: paper["average_rating"] for paper in meta_data}

# ---- Collect all temperatures ----
temperatures = sorted({t for scores in ratings_data.values() for t in scores.keys()})

# ---- Plot ----
paper_ids = list(ratings_data.keys())

for temp in temperatures:
    values = [ratings_data[pid].get(temp, None) for pid in paper_ids]
    plt.plot(paper_ids, values, marker='o', label=f"Temp {temp}")

# Plot average ratings
avg_values = [avg_ratings.get(pid, None) for pid in paper_ids]
plt.plot(paper_ids, avg_values, marker='s', linestyle='--', color='black', label="Average")

plt.xlabel("Papers")
plt.ylabel("Rating")
plt.title("Ratings across Papers by Temperature and Average")
plt.xticks(rotation=45, ha='right')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

