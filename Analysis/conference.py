import json
import matplotlib.pyplot as plt

# ---- Load data ----
# Load JSONL file
jsonl_file = "Data Output/iclr2024_conference.jsonl"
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
r1 = []
r2 = []
r3 = []

for entry in jsonl_data:
    pid = entry["paper_id"]
    if pid in avg_ratings:
        # Use paper titles instead of IDs (easier to read on x-axis)
        papers.append(pid)

        avg.append(avg_ratings[pid])
        r1.append(entry["scores"][0]["rating"] if len(entry["scores"]) > 0 else None)
        r2.append(entry["scores"][1]["rating"] if len(entry["scores"]) > 1 else None)
        r3.append(entry["scores"][2]["rating"] if len(entry["scores"]) > 2 else None)

# ---- Plotting ----
plt.figure(figsize=(12,6))
plt.plot(papers, avg, marker='o', label="Average Rating (JSON)", color="blue")
plt.plot(papers, r1, marker='o', label="1st Rating (JSONL)", color="red")
plt.plot(papers, r2, marker='o', label="2nd Rating (JSONL)", color="green")
plt.plot(papers, r3, marker='o', label="3rd Rating (JSONL)", color="orange")

plt.xlabel("Papers")
plt.ylabel("Ratings")
plt.title("Ratings per Paper")
plt.legend()
plt.grid(True)
plt.xticks(rotation=45, ha="right")  # rotate titles for readability
plt.tight_layout()
plt.show()
