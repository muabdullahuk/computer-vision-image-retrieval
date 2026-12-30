# Finding visually similar vehicles

If a search interface shows five vehicles, which visual descriptors put the most relevant results on screen?

| Representation | First match correct | Precision at five | Mean average precision |
| --- | ---: | ---: | ---: |
| Colour | 25.0% | 23.0% | 0.264 |
| Texture | **36.7%** | 25.7% | **0.314** |
| Shape | 16.7% | 17.0% | 0.228 |
| Combined | 31.7% | **27.0%** | 0.295 |

Texture led on mean average precision across the full gallery. The small differences warrant evaluation on a larger collection.

## Choosing the retrieval metric

For a single suggested match, texture returned the correct category on 22 of 60 queries, compared with 19 for the combined descriptors. For a five-image results page the ranking reverses. The combined descriptors returned 81 relevant images, compared with 77 for texture. Choose the metric that reflects how many results a user actually sees.

## Reproduce offline

Run from the repository root with Python 3.12. No downloads or external packages are required.

```bash
python -m unittest -v
python study.py
```

[Results](results.json) include the combined ranking for each class. Cars reached 35% precision at five, compared with 20% for motorcycles.

## Evaluation protocol

Each of the 60 images takes one turn as the query. The gallery contains 59 images, including 11 from the query category. Random ranking would therefore give expected precision of 11/59, or 18.6%. A match means the same vehicle class. Category labels enter only at scoring time.

For each query, [the ranker](study.py) estimates feature scales on the gallery. It ignores constant dimensions and averages squared standardised differences within each feature block before summing blocks. Ties use stable image IDs. Average precision is the mean of precision at every relevant rank. The report averages those scores over queries.

## Data and scope

[Feature vectors](features.json) come from the image retrieval component of my database coursework. This evaluation extends that work. The five classes contain 12 examples each. The repository excludes the original photographs, filenames and paths.

| Block | Columns in order |
| --- | --- |
| Colour | Red, green and blue channel means |
| Texture | GLCM contrast, dissimilarity, homogeneity, energy, correlation and angular second moment |
| Shape | Edge density followed by seven log-transformed Hu moments |

The benchmark starts from saved descriptors. It does not recreate image preprocessing. Shared galleries make query outcomes dependent. A category match is an imperfect proxy for visual similarity.
