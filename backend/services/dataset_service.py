import os
import csv

def get_dataset_info(filename):

    file_path = os.path.join("dataset", filename)

    if not os.path.exists(file_path):
        return None

    size = os.path.getsize(file_path)

    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        reader = csv.reader(file)

        headers = next(reader)

        rows = sum(1 for _ in reader)

    return {
        "filename": filename,
        "size": size,
        "rows": rows,
        "columns": len(headers),
        "header_names": headers[:10]   # Show first 10 column names
    }