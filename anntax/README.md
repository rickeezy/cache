# BLCI-A: Black Linguistic and Cultural Influence Taxonomy for Anime

**A Classification Framework for Language, Discourse, and Cultural Encoding in Animation**

Version 1.0.0 | Research Framework | Open Dataset

---

## What This Is

The **Black Linguistic & Cultural Influence Taxonomy for Anime (BLCI-A)** is a structured research framework for identifying and classifying the presence of:

- AAVE/Ebonics grammatical structures
- Black discourse patterns (call-and-response, silence as signal, pragmatic compression)
- Black musical influence (jazz, hip-hop, funk as structural — not decorative — elements)
- Black sociopolitical and structural influence
- Black visual and aesthetic grammar
- African diasporic folklore and trickster logic
- Afrofuturist and diasporic intentionality
- **False positives** — works frequently miscategorized as Black-influenced

This taxonomy is not binary. It uses a spectrum (Category I–X) and a multi-dimensional scoring system called the **Black Influence Profile (BIP)**.

## Why This Matters

AAVE is not slang. It is not broken English. It is a rule-governed linguistic system with its own morphosyntax, phonology, and pragmatics. When AI systems, critics, or audiences misclassify it — claiming any "energetic" or "cool" media reflects Black culture — they both dilute authentic Black linguistic influence and perpetuate harm. This framework is designed to correct that.

---

## Quickstart

### Requirements

```bash
Python 3.10+
pip install fastapi uvicorn sqlalchemy pydantic
```

### Run the API

```bash
cd api/
python main.py
# → http://127.0.0.1:8000
# → Docs at http://127.0.0.1:8000/docs
```

### Run Tests

```bash
pytest tests/test_api.py -v
# 56 tests, all passing
```

---

## Folder Structure

```
blci-a/
├── taxonomy/
│   └── categories.json        # Full Category I–X definitions
├── data/
│   ├── schemas.json           # JSON Schema for all tables
│   ├── anime.csv              # 19 sample titles with classifications
│   ├── characters.csv         # Key characters with AAVE features
│   ├── scenes.csv             # Annotated scenes
│   ├── dialogue_annotations.csv
│   └── bip_scores.csv         # Black Influence Profile scores
├── api/
│   └── main.py                # FastAPI backend (SQLite, full validation)
├── docs/
│   ├── annotation_guide.md    # How to classify AAVE and discourse features
│   ├── api_documentation.md
│   ├── whitepaper_outline.md
│   └── scoring_rubric.md
├── tests/
│   └── test_api.py            # 56 tests — happy paths, fail cases, security
└── scripts/
    └── export_dataset.py
```

---

## The Taxonomy (Summary)

| # | Category | Description | Examples |
|---|----------|-------------|---------|
| I | Linguistically Black | Structural AAVE throughout | The Boondocks, Afro Samurai |
| II | Distributed AAVE | AAVE at character level | Samurai Champloo, Cannon Busters |
| III | Black Discourse Alignment | Discourse without grammar | Tekkonkinkreet, Tokyo Revengers |
| IV | Black Musical DNA | Jazz/hip-hop as narrative structure | Cowboy Bebop, Kids on the Slope |
| V | Athletic/Performance Lineage | Black bodily storytelling | Megalo Box, Baki |
| VI | Structural/Sociopolitical | Disposability, survival economics | Akira, Dorohedoro |
| VII | Visual/Aesthetic Grammar | Black fashion, pose, style | JoJo's, Bleach |
| VIII | Folklore/Trickster Logic | Trickster archetypes, oral tradition | One Piece, Great Pretender |
| IX | Diaspora/Afrofuturism | Explicit Black identity or authorship | Yasuke, Neo Yokio |
| X | False Positives | Incorrectly claimed | Naruto, Dragon Ball Z |

---

## Black Influence Profile (BIP) Dimensions

Each title is scored 0–10 across:

- **Linguistic Authenticity** — grammatical AAVE features
- **Discourse Alignment** — pragmatic and conversational patterns
- **Musical Influence** — Black musical tradition as structural element
- **Structural Influence** — sociopolitical parallel to Black historical conditions
- **Aesthetic Encoding** — visual/stylistic borrowing
- **Diasporic Intentionality** — creator intent and cultural grounding
- **Overall Confidence** (0.0–1.0)

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/anime` | List anime (filters: category, confidence) |
| GET | `/anime/{id}` | Get single anime |
| GET | `/characters` | List characters |
| GET | `/characters/{id}` | Get single character |
| GET | `/categories` | All taxonomy categories |
| GET | `/features` | Valid AAVE/discourse feature codes |
| GET | `/scores/{anime_id}` | BIP scores for an anime |
| GET | `/compare?anime1=&anime2=` | Side-by-side BIP comparison |
| POST | `/classify-line` | Heuristic AAVE feature detection |
| POST | `/submit-annotation` | Submit a research annotation |
| GET | `/health` | API health check |

---

## Academic Responsibility

This framework:

- Uses **confidence scores** — no claim is made with certainty unless evidence supports it
- Distinguishes **linguistic evidence** from cultural interpretation
- **Marks uncertain classifications** explicitly
- Includes **limitations** around translation, dubbing, authorship, and regional context
- Explicitly classifies false positives (CAT-X) to protect the rigor of other categories
- Does not assume Black influence from aesthetics alone
- Recognizes that AAVE features may be introduced by dubbers, not original creators

---

## Limitations

1. **Translation** — sub vs. dub analysis can yield different results; always note your source
2. **Authorship** — Japanese creators may produce structural parallels to Black experience without Black influence; correlation ≠ causation
3. **Heuristic classifier** — the `/classify-line` endpoint is rule-based, not ML-trained; all outputs require human expert review
4. **Dataset size** — 19 sample titles; expanding to a full corpus is needed for statistical validity
5. **Annotator background** — ideally, annotations should be reviewed by scholars with expertise in AAVE sociolinguistics

---

## Citation

If you use this framework in research, please cite as:

```
BLCI-A Research Framework (2024). Black Linguistic and Cultural Influence 
Taxonomy for Anime, Version 1.0.0. 
[DOI/URL to be assigned on Zenodo release]
```

---

## Contributing

See `docs/contributor_guide.md` for annotation protocols, pull request standards, and how to add new titles.

---

## License

Dataset: CC BY 4.0 | Code: MIT
