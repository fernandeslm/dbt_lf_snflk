import csv
import re
from pathlib import Path

source = Path("seeds/yds_data.csv")
output = Path("seeds/yds_data_clean.csv")

with source.open("r", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.reader(f))

headers = []
used = set()

for i, raw in enumerate(rows[0]):
    name = re.sub(r"[^a-zA-Z0-9]+", "_", raw.strip().lower()).strip("_")
    if not name:
        name = f"unnamed_column_{i + 1}"

    base = name
    suffix = 2
    while name in used:
        name = f"{base}_{suffix}"
        suffix += 1

    headers.append(name)
    used.add(name)

with output.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(headers)
    writer.writerows(rows[1:])

print(f"Cleaned CSV written to {output}")