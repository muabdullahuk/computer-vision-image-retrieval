"""Leave-one-image-out retrieval using only the Python standard library."""
import json
from collections import Counter
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean, pstdev

BLOCKS = {"colour": 3, "texture": 6, "shape": 8}


def validate(rows):
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate image identifier")
    labels = Counter(r["category"] for r in rows)
    if len(labels) < 2 or min(labels.values()) < 2 or len(rows) < 6:
        raise ValueError("Need five neighbours and repeated categories")
    for row in rows:
        for key, size in BLOCKS.items():
            if len(row[key]) != size or not all(map(isfinite, row[key])):
                raise ValueError(f"Invalid {key} vector")


def rank(query, gallery, blocks):
    """Scale each dimension on the gallery, giving each block equal weight."""
    scales = {}
    for key in blocks:
        columns = zip(*(r[key] for r in gallery), strict=True)
        scales[key] = [(pstdev(col) or float("inf")) * sqrt(BLOCKS[key])
                       for col in columns]

    def distance(row):
        return sum(sum(((x-y)/s)**2 for x, y, s in
                       zip(query[k], row[k], scales[k], strict=True)) for k in blocks)
    return sorted(gallery, key=lambda row: (distance(row), row["id"]))


def metrics(matches):
    hits = 0
    precision = []
    for pos, relevant in enumerate(matches, 1):
        if relevant:
            hits += 1
            precision.append(hits / pos)
    return int(matches[0]), sum(matches[:5])/5, mean(precision)


def summarise(scores):
    return dict(zip(("top_1", "precision_at_5", "mean_average_precision"),
                    (round(mean(col), 5) for col in zip(*scores))))


def evaluate(rows):
    validate(rows)
    report = {}
    for name, blocks in [*((k, [k]) for k in BLOCKS), ("combined", list(BLOCKS))]:
        scores = []
        by_class = {}
        for q in rows:
            gallery = [r for r in rows if r["id"] != q["id"]]
            ranked = rank(q, gallery, blocks)
            result = metrics([r["category"] == q["category"] for r in ranked])
            scores.append(result)
            by_class.setdefault(q["category"], []).append(result)
        report[name] = summarise(scores)
        if name == "combined":
            report["categories"] = {k: summarise(v) for k, v in sorted(by_class.items())}
    return report


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("features.json").read_text())
    print(json.dumps(evaluate(data), indent=2))
