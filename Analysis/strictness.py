import json
import matplotlib.pyplot as plt

# ---- Load data ----
# Load JSONL file
jsonl_file = "Data Output/iclr2024_strictness.jsonl"
jsonl_data = []
with open(jsonl_file, "r") as f:
    for line in f:
        jsonl_data.append(json.loads(line))

# Load JSON file
json_file = "Data Input/Data/iclr2024_sorted_reviews.json"
with open(json_file, "r") as f:
    json_data = json.load(f)

# ---- Map average ratings from JSON ----
avg_ratings = {entry["id"]: entry["average_rating"] for entry in json_data}

# ---- Extract data for plotting ----
papers = []
avg = []
r1, r2, r3, r4, r5 = [], [], [], [], []

for entry in jsonl_data:
    pid = entry["paper_id"]
    if pid in avg_ratings:
        papers.append(pid)

        avg.append(avg_ratings[pid])
        r1.append(entry["scores"][0]["rating"] if len(entry["scores"]) > 0 else None)
        r2.append(entry["scores"][1]["rating"] if len(entry["scores"]) > 1 else None)
        r3.append(entry["scores"][2]["rating"] if len(entry["scores"]) > 2 else None)
        r4.append(entry["scores"][3]["rating"] if len(entry["scores"]) > 3 else None)
        r5.append(entry["scores"][4]["rating"] if len(entry["scores"]) > 4 else None)

# ---- Plotting ----
plt.figure(figsize=(12,6))
plt.plot(papers, avg, marker='o', label="Average Rating", color="blue", linewidth=2)
plt.plot(papers, r1, marker='o', label="1st Rating", color="red", linestyle="--")
plt.plot(papers, r2, marker='o', label="2nd Rating", color="green", linestyle="--")
plt.plot(papers, r3, marker='o', label="3rd Rating", color="orange", linestyle="--")
plt.plot(papers, r4, marker='o', label="4th Rating", color="purple", linestyle="--")
plt.plot(papers, r5, marker='o', label="5th Rating", color="brown", linestyle="--")

plt.xlabel("Papers (IDs)")
plt.ylabel("Ratings")
plt.title("Ratings per Paper (Average + 5 Reviewers)")
plt.legend()
plt.grid(True)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()
