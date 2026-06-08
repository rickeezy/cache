"""
BLCI-A API Test Suite
Tests: correctness, validation, fail cases, injection attempts, rate limit, edge cases.
Run: pytest tests/test_api.py -v
"""

import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Make api/ importable
sys.path.insert(0, str(Path(__file__).parent.parent / "api"))
from main import app, Base, engine, SessionLocal, _seed_categories, _seed_anime, _seed_characters, _seed_bip_scores

# ---------------------------------------------------------------------------
# Setup: fresh in-memory DB per test session
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    _seed_categories(db)
    _seed_anime(db)
    _seed_characters(db)
    _seed_bip_scores(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session")
def client():
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c


# ===========================================================================
# Health
# ===========================================================================

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


# ===========================================================================
# Categories
# ===========================================================================

def test_list_categories_returns_10(client):
    r = client.get("/categories")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 10


def test_category_codes_unique(client):
    r = client.get("/categories")
    codes = [c["code"] for c in r.json()]
    assert len(codes) == len(set(codes))


def test_get_category_1(client):
    r = client.get("/categories/1")
    assert r.status_code == 200
    assert r.json()["label"] == "Linguistically Black"


def test_get_category_10(client):
    r = client.get("/categories/10")
    assert r.status_code == 200
    assert r.json()["label"] == "False Positives"


def test_get_category_not_found(client):
    r = client.get("/categories/99")
    assert r.status_code == 404


def test_get_category_id_zero(client):
    r = client.get("/categories/0")
    assert r.status_code in (404, 422)


# ===========================================================================
# Anime
# ===========================================================================

def test_list_anime_returns_19(client):
    r = client.get("/anime?limit=50")
    assert r.status_code == 200
    assert len(r.json()) == 19


def test_get_anime_boondocks(client):
    r = client.get("/anime/1")
    assert r.status_code == 200
    assert "Boondocks" in r.json()["title"]


def test_get_anime_not_found(client):
    r = client.get("/anime/9999")
    assert r.status_code == 404


def test_filter_by_category(client):
    r = client.get("/anime?category_id=10")
    assert r.status_code == 200
    titles = [a["title"] for a in r.json()]
    assert "Naruto" in titles
    assert "Dragon Ball Z" in titles
    # No CAT-I titles should appear
    assert "The Boondocks" not in titles


def test_filter_by_min_confidence(client):
    r = client.get("/anime?min_confidence=0.90")
    assert r.status_code == 200
    for a in r.json():
        assert a["confidence_score"] >= 0.90


def test_anime_confidence_bounds(client):
    r = client.get("/anime?limit=50")
    for a in r.json():
        assert 0.0 <= a["confidence_score"] <= 1.0, f"OOB confidence for {a['title']}"


def test_anime_category_ids_valid(client):
    r = client.get("/anime?limit=50")
    for a in r.json():
        assert 1 <= a["category_id"] <= 10


def test_pagination_skip(client):
    r1 = client.get("/anime?limit=5&skip=0")
    r2 = client.get("/anime?limit=5&skip=5")
    ids1 = {a["id"] for a in r1.json()}
    ids2 = {a["id"] for a in r2.json()}
    assert ids1.isdisjoint(ids2)


def test_negative_skip_rejected(client):
    r = client.get("/anime?skip=-1")
    assert r.status_code == 422


def test_limit_capped_at_100(client):
    r = client.get("/anime?limit=500")
    # Should return ≤ 100; we only have 19 so just check no 422
    assert r.status_code == 200
    assert len(r.json()) <= 100


# ===========================================================================
# Characters
# ===========================================================================

def test_list_characters(client):
    r = client.get("/characters?limit=50")
    assert r.status_code == 200
    assert len(r.json()) >= 10


def test_filter_characters_by_anime(client):
    r = client.get("/characters?anime_id=1")
    assert r.status_code == 200
    names = [c["name"] for c in r.json()]
    assert "Huey Freeman" in names


def test_get_character_by_id(client):
    r = client.get("/characters/1")
    assert r.status_code == 200
    assert r.json()["name"] == "Huey Freeman"


def test_get_character_not_found(client):
    r = client.get("/characters/9999")
    assert r.status_code == 404


# ===========================================================================
# Features
# ===========================================================================

def test_features_endpoint(client):
    r = client.get("/features")
    assert r.status_code == 200
    data = r.json()
    assert "aave_grammatical" in data
    assert "zero_copula" in data["aave_grammatical"]
    assert data["total"] > 0


# ===========================================================================
# BIP Scores
# ===========================================================================

def test_scores_for_boondocks(client):
    r = client.get("/scores/1")
    assert r.status_code == 200
    scores = r.json()["scores"]
    assert scores["linguistic_authenticity"] >= 9.0
    assert scores["overall_confidence"] >= 0.9


def test_scores_for_false_positive_naruto(client):
    r = client.get("/scores/18")
    assert r.status_code == 200
    scores = r.json()["scores"]
    assert scores["linguistic_authenticity"] <= 1.0


def test_scores_not_found(client):
    r = client.get("/scores/9999")
    assert r.status_code == 404


def test_all_scores_within_bounds(client):
    r = client.get("/anime?limit=50")
    for anime in r.json():
        sr = client.get(f"/scores/{anime['id']}")
        if sr.status_code == 200:
            for dim, val in sr.json()["scores"].items():
                if dim == "overall_confidence":
                    assert 0.0 <= val <= 1.0, f"OOB confidence for anime {anime['id']}"
                else:
                    assert 0.0 <= val <= 10.0, f"OOB score {dim} for anime {anime['id']}"


# ===========================================================================
# Compare
# ===========================================================================

def test_compare_two_anime(client):
    r = client.get("/compare?anime1=1&anime2=7")
    assert r.status_code == 200
    data = r.json()
    assert "comparison" in data
    assert "The Boondocks" in data["anime_1"]["title"] or "The Boondocks" in data["anime_2"]["title"]


def test_compare_same_anime_rejected(client):
    r = client.get("/compare?anime1=1&anime2=1")
    assert r.status_code == 400


def test_compare_missing_param(client):
    r = client.get("/compare?anime1=1")
    assert r.status_code == 422


def test_compare_nonexistent_anime(client):
    r = client.get("/compare?anime1=1&anime2=9999")
    assert r.status_code == 404


# ===========================================================================
# Classify Line — happy paths
# ===========================================================================

def test_classify_zero_copula(client):
    r = client.post("/classify-line", json={"line": "He nice but she crazy"})
    assert r.status_code == 200
    data = r.json()
    assert "zero_copula" in data["detected_features"]


def test_classify_habitual_be(client):
    r = client.post("/classify-line", json={"line": "She be doing that every day"})
    assert r.status_code == 200
    assert "habitual_be" in r.json()["detected_features"]


def test_classify_negative_concord(client):
    r = client.post("/classify-line", json={"line": "I don't know nothing about that"})
    assert r.status_code == 200
    assert "negative_concord" in r.json()["detected_features"]


def test_classify_no_features(client):
    r = client.post("/classify-line", json={"line": "The weather is quite pleasant today."})
    assert r.status_code == 200
    data = r.json()
    assert data["feature_count"] == 0
    assert data["estimated_confidence"] < 0.1


def test_classify_response_has_warning(client):
    r = client.post("/classify-line", json={"line": "She be nice"})
    assert "warning" in r.json()


# ===========================================================================
# Classify Line — fail / edge cases
# ===========================================================================

def test_classify_empty_line_rejected(client):
    r = client.post("/classify-line", json={"line": ""})
    assert r.status_code == 422


def test_classify_line_too_long(client):
    r = client.post("/classify-line", json={"line": "x" * 2001})
    assert r.status_code == 422


def test_classify_line_missing_field(client):
    r = client.post("/classify-line", json={})
    assert r.status_code == 422


def test_classify_script_injection(client):
    """XSS / script tags should not cause a 500 — they should be processed safely."""
    r = client.post("/classify-line", json={"line": "<script>alert('xss')</script>"})
    assert r.status_code == 200  # processed as plain text
    # No AAVE features should be found in a script tag
    assert r.json()["feature_count"] == 0


def test_classify_sql_injection_string(client):
    """SQL injection attempt should be safely handled."""
    r = client.post("/classify-line", json={"line": "' OR 1=1; DROP TABLE anime; --"})
    # SQLAlchemy parameterized queries protect us; should return 200
    assert r.status_code == 200


def test_classify_unicode_input(client):
    r = client.post("/classify-line", json={"line": "あの人 be doing that 毎日"})
    assert r.status_code == 200


def test_classify_null_character_name(client):
    r = client.post("/classify-line", json={"line": "He nice", "character_name": None})
    assert r.status_code == 200


# ===========================================================================
# Annotation submission — happy paths
# ===========================================================================

def test_submit_annotation_valid(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "episode": 3,
        "timecode_start": "00:11:30",
        "character_name": "Huey Freeman",
        "text_original": "Granddad be thinking he know everything",
        "aave_features": ["habitual_be", "zero_copula"],
        "confidence": 0.97,
        "flagged_uncertain": False,
        "annotator_notes": "Strong habitual be usage",
    })
    assert r.status_code == 201
    assert "id" in r.json()


def test_submit_annotation_flagged_uncertain(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 15,
        "text_original": "I once defeated a thousand men!",
        "aave_features": ["tonal_emphasis"],
        "confidence": 0.55,
        "flagged_uncertain": True,
    })
    assert r.status_code == 201
    assert r.json()["flagged_uncertain"] is True


# ===========================================================================
# Annotation — fail / validation cases
# ===========================================================================

def test_submit_annotation_invalid_anime_id(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 9999,
        "text_original": "some dialogue",
        "aave_features": [],
        "confidence": 0.5,
    })
    assert r.status_code == 404


def test_submit_annotation_invalid_feature(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "text_original": "test line",
        "aave_features": ["fake_feature_xyz"],
        "confidence": 0.5,
    })
    assert r.status_code == 422


def test_submit_annotation_confidence_out_of_range(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "text_original": "test",
        "aave_features": [],
        "confidence": 1.5,  # > 1.0
    })
    assert r.status_code == 422


def test_submit_annotation_empty_text(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "text_original": "",
        "aave_features": [],
        "confidence": 0.5,
    })
    assert r.status_code == 422


def test_submit_annotation_text_too_long(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "text_original": "a" * 2001,
        "aave_features": [],
        "confidence": 0.5,
    })
    assert r.status_code == 422


def test_submit_annotation_invalid_timecode_format(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "text_original": "test",
        "timecode_start": "99:99",  # wrong format
        "aave_features": [],
        "confidence": 0.5,
    })
    assert r.status_code == 422


def test_submit_annotation_too_many_features(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "text_original": "test",
        "aave_features": list(range(25)),  # not valid strings, also too many
        "confidence": 0.5,
    })
    assert r.status_code == 422


def test_submit_annotation_negative_episode(client):
    r = client.post("/submit-annotation", json={
        "anime_id": 1,
        "episode": -1,
        "text_original": "test",
        "aave_features": [],
        "confidence": 0.5,
    })
    assert r.status_code == 422


# ===========================================================================
# Data integrity checks
# ===========================================================================

def test_cat_x_titles_classified_correctly(client):
    """Naruto and DBZ must be CAT-X."""
    for name, expected_cat in [("Naruto", 10), ("Dragon Ball Z", 10)]:
        r = client.get("/anime?limit=50")
        matches = [a for a in r.json() if name in a["title"]]
        assert matches, f"Missing: {name}"
        assert matches[0]["category_id"] == expected_cat, f"{name} should be CAT-X"


def test_cat_i_titles_classified_correctly(client):
    """The Boondocks, Afro Samurai, Michiko & Hatchin must be CAT-I."""
    r = client.get("/anime?limit=50")
    cat1 = [a["title"] for a in r.json() if a["category_id"] == 1]
    for title in ["The Boondocks", "Afro Samurai", "Michiko"]:
        assert any(title in t for t in cat1), f"{title} should be CAT-I"


def test_yasuke_is_cat_ix(client):
    r = client.get("/anime?limit=50")
    yasuke = next((a for a in r.json() if "Yasuke" in a["title"]), None)
    assert yasuke is not None
    assert yasuke["category_id"] == 9


def test_all_19_titles_present(client):
    expected = {
        "The Boondocks", "Afro Samurai", "Michiko & Hatchin", "Gachiakuta",
        "Cannon Busters", "Samurai Champloo", "Cowboy Bebop", "Carole & Tuesday",
        "Kids on the Slope", "Megalo Box", "Akira", "Dorohedoro",
        "JoJo's Bizarre Adventure", "Bleach", "One Piece", "Yasuke",
        "Neo Yokio", "Naruto", "Dragon Ball Z",
    }
    r = client.get("/anime?limit=50")
    titles = {a["title"] for a in r.json()}
    missing = expected - titles
    assert not missing, f"Missing titles: {missing}"
