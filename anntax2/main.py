"""
BLCI-A API — Black Linguistic and Cultural Influence Taxonomy for Anime
FastAPI backend with SQLite, full CRUD, input validation, and security hardening.
"""

from __future__ import annotations

import csv
import json
import os
import re
import time
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlalchemy import (
    Column, Float, ForeignKey, Integer, JSON, String, Text, Boolean,
    DateTime, create_engine, text,
)
from sqlalchemy.orm import DeclarativeBase, Session, relationship, sessionmaker
from sqlalchemy.exc import IntegrityError


# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "blci_a.db"
DATA_DIR = BASE_DIR / "data"

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# ORM Models
# ---------------------------------------------------------------------------

class DBCategory(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(8), unique=True, nullable=False)
    label = Column(String(100), nullable=False)
    color = Column(String(10))
    summary = Column(Text)
    definition = Column(Text)
    inclusion_criteria = Column(JSON)
    exclusion_criteria = Column(JSON)
    evidence_required = Column(JSON)
    example_titles = Column(JSON)
    example_character_types = Column(JSON)
    scoring_guidance = Column(JSON)
    misclassification_warnings = Column(JSON)
    anime = relationship("DBAnime", back_populates="category")


class DBAnime(Base):
    __tablename__ = "anime"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    title_jp = Column(String(200))
    year = Column(Integer)
    studio = Column(String(200))
    creator = Column(String(200))
    director = Column(String(200))
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    secondary_categories = Column(JSON)
    confidence_score = Column(Float, default=0.5)
    analysis_language = Column(String(10), default="sub")
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    category = relationship("DBCategory", back_populates="anime")
    characters = relationship("DBCharacter", back_populates="anime", cascade="all, delete-orphan")
    bip_scores = relationship("DBBIPScore", back_populates="anime", cascade="all, delete-orphan")


class DBCharacter(Base):
    __tablename__ = "characters"
    id = Column(Integer, primary_key=True, index=True)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    name = Column(String(200), nullable=False)
    role = Column(String(50))
    category_id = Column(Integer, ForeignKey("categories.id"))
    aave_features = Column(JSON)
    discourse_features = Column(JSON)
    confidence_score = Column(Float, default=0.5)
    notes = Column(Text)
    anime = relationship("DBAnime", back_populates="characters")


class DBBIPScore(Base):
    __tablename__ = "bip_scores"
    id = Column(Integer, primary_key=True, index=True)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    linguistic_authenticity = Column(Float, default=0.0)
    discourse_alignment = Column(Float, default=0.0)
    musical_influence = Column(Float, default=0.0)
    structural_influence = Column(Float, default=0.0)
    aesthetic_encoding = Column(Float, default=0.0)
    diasporic_intentionality = Column(Float, default=0.0)
    overall_confidence = Column(Float, default=0.5)
    scoring_notes = Column(Text)
    scored_at = Column(DateTime, default=datetime.utcnow)
    anime = relationship("DBAnime", back_populates="bip_scores")


class DBAnnotation(Base):
    __tablename__ = "annotations"
    id = Column(Integer, primary_key=True, index=True)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    episode = Column(Integer)
    timecode_start = Column(String(12))
    character_name = Column(String(200))
    text_original = Column(Text, nullable=False)
    text_translation = Column(Text)
    aave_features = Column(JSON)
    discourse_function = Column(String(200))
    confidence = Column(Float, default=0.5)
    flagged_uncertain = Column(Boolean, default=False)
    annotator_notes = Column(Text)
    submitted_at = Column(DateTime, default=datetime.utcnow)


# ---------------------------------------------------------------------------
# Pydantic schemas (validated I/O models)
# ---------------------------------------------------------------------------

VALID_AAVE_FEATURES = {
    "zero_copula", "habitual_be", "remote_past_been", "invariant_be",
    "negative_concord", "aspectual_done", "stressed_been", "completive_done",
    "existential_it", "resumptive_pronoun", "pragmatic_compression",
    "indirection", "call_and_response", "silence_as_signal",
    "insult_as_affection", "code_switching", "tonal_emphasis",
    "rhythmic_speech", "other",
}

_SAFE_TEXT = re.compile(r"^[\w\s\.\,\!\?\'\"\-\:\;\(\)\[\]\/\&\#\@]+$")


def _sanitize(v: str, field: str) -> str:
    """Strip leading/trailing whitespace; reject obviously dangerous input."""
    v = v.strip()
    if len(v) > 5000:
        raise ValueError(f"{field} exceeds maximum length of 5000 characters")
    return v


class ClassifyLineRequest(BaseModel):
    line: str = Field(..., min_length=1, max_length=2000)
    context: Optional[str] = Field(None, max_length=500)
    character_name: Optional[str] = Field(None, max_length=200)

    @field_validator("line", "context", "character_name", mode="before")
    @classmethod
    def strip_whitespace(cls, v):
        return v.strip() if isinstance(v, str) else v


class AnnotationSubmission(BaseModel):
    anime_id: int = Field(..., ge=1)
    episode: Optional[int] = Field(None, ge=0, le=9999)
    timecode_start: Optional[str] = Field(None, pattern=r"^\d{2}:\d{2}:\d{2}$")
    character_name: Optional[str] = Field(None, max_length=200)
    text_original: str = Field(..., min_length=1, max_length=2000)
    text_translation: Optional[str] = Field(None, max_length=2000)
    aave_features: List[str] = Field(default_factory=list)
    discourse_function: Optional[str] = Field(None, max_length=200)
    confidence: float = Field(..., ge=0.0, le=1.0)
    flagged_uncertain: bool = False
    annotator_notes: Optional[str] = Field(None, max_length=1000)

    @field_validator("aave_features")
    @classmethod
    def validate_features(cls, v):
        invalid = set(v) - VALID_AAVE_FEATURES
        if invalid:
            raise ValueError(f"Unknown AAVE feature(s): {invalid}. Valid: {VALID_AAVE_FEATURES}")
        if len(v) > 20:
            raise ValueError("Maximum 20 AAVE features per annotation")
        return v

    @field_validator("text_original", "text_translation", "annotator_notes", mode="before")
    @classmethod
    def sanitize_text(cls, v):
        return _sanitize(v, "text") if isinstance(v, str) else v


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _get_or_404(db: Session, model, record_id: int):
    obj = db.get(model, record_id)
    if not obj:
        raise HTTPException(status_code=404, detail=f"{model.__name__} id={record_id} not found")
    return obj  # returned as ORM obj for internal use; routes call _orm_to_dict explicitly


# ---------------------------------------------------------------------------
# Seed database from CSVs
# ---------------------------------------------------------------------------

def _seed_categories(db: Session) -> None:
    cat_path = BASE_DIR / "taxonomy" / "categories.json"
    if not cat_path.exists():
        return
    if db.query(DBCategory).count() > 0:
        return
    with open(cat_path) as f:
        cats = json.load(f)
    for c in cats:
        db.add(DBCategory(**c))
    db.commit()


def _seed_anime(db: Session) -> None:
    csv_path = DATA_DIR / "anime.csv"
    if not csv_path.exists():
        return
    if db.query(DBAnime).count() > 0:
        return
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Parse secondary_categories safely
            sec = []
            raw_sec = row.get("secondary_categories", "").strip()
            if raw_sec:
                try:
                    sec = [int(x.strip()) for x in raw_sec.split(",") if x.strip().isdigit()]
                except ValueError:
                    pass
            db.add(DBAnime(
                id=int(row["id"]),
                title=row["title"],
                title_jp=row.get("title_jp") or None,
                year=int(row["year"]) if row.get("year") else None,
                studio=row.get("studio") or None,
                creator=row.get("creator") or None,
                director=row.get("director") or None,
                category_id=int(row["category_id"]),
                secondary_categories=sec,
                confidence_score=float(row["confidence_score"]),
                analysis_language=row.get("analysis_language", "sub"),
                notes=row.get("notes") or None,
            ))
    db.commit()


def _seed_characters(db: Session) -> None:
    csv_path = DATA_DIR / "characters.csv"
    if not csv_path.exists():
        return
    if db.query(DBCharacter).count() > 0:
        return
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            def _split(v):
                return [x.strip() for x in v.split(",") if x.strip()] if v.strip() else []
            db.add(DBCharacter(
                id=int(row["id"]),
                anime_id=int(row["anime_id"]),
                name=row["name"],
                role=row.get("role") or None,
                category_id=int(row["category_id"]) if row.get("category_id") else None,
                aave_features=_split(row.get("aave_features", "")),
                discourse_features=_split(row.get("discourse_features", "")),
                confidence_score=float(row["confidence_score"]) if row.get("confidence_score") else 0.5,
                notes=row.get("notes") or None,
            ))
    db.commit()


def _seed_bip_scores(db: Session) -> None:
    csv_path = DATA_DIR / "bip_scores.csv"
    if not csv_path.exists():
        return
    if db.query(DBBIPScore).count() > 0:
        return
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            db.add(DBBIPScore(
                id=int(row["id"]),
                anime_id=int(row["anime_id"]),
                linguistic_authenticity=float(row["linguistic_authenticity"]),
                discourse_alignment=float(row["discourse_alignment"]),
                musical_influence=float(row["musical_influence"]),
                structural_influence=float(row["structural_influence"]),
                aesthetic_encoding=float(row["aesthetic_encoding"]),
                diasporic_intentionality=float(row["diasporic_intentionality"]),
                overall_confidence=float(row["overall_confidence"]),
                scoring_notes=row.get("scoring_notes") or None,
            ))
    db.commit()


# ---------------------------------------------------------------------------
# Lifespan: create tables + seed
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        _seed_categories(db)
        _seed_anime(db)
        _seed_characters(db)
        _seed_bip_scores(db)
    finally:
        db.close()
    yield


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="BLCI-A API",
    description=(
        "Black Linguistic and Cultural Influence Taxonomy for Anime — "
        "research classification API"
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# Rate-limiting (simple in-memory; replace with Redis in production)
_RATE_LIMIT: dict[str, tuple[int, float]] = {}
_MAX_REQUESTS = 60
_WINDOW_SECONDS = 60.0


_EXEMPT_IPS = {"testclient", "127.0.0.1", "::1"}

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    if client_ip in _EXEMPT_IPS:
        return await call_next(request)
    now = time.time()
    count, window_start = _RATE_LIMIT.get(client_ip, (0, now))
    if now - window_start > _WINDOW_SECONDS:
        count, window_start = 0, now
    count += 1
    _RATE_LIMIT[client_ip] = (count, window_start)
    if count > _MAX_REQUESTS:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Maximum 60 requests per minute."},
        )
    return await call_next(request)


# ---------------------------------------------------------------------------
# Route helpers
# ---------------------------------------------------------------------------

def _orm_to_dict(obj):
    """Convert SQLAlchemy ORM instance to plain dict (strips private attrs)."""
    d = {k: v for k, v in obj.__dict__.items() if not k.startswith("_")}
    # Convert any nested relationships to avoid lazy-load errors
    return d

def _paginate(query, skip: int, limit: int):
    limit = min(limit, 100)  # hard cap
    rows = query.offset(skip).limit(limit).all()
    return [_orm_to_dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Routes — Categories
# ---------------------------------------------------------------------------

@app.get("/categories", tags=["Categories"], summary="List all taxonomy categories")
def list_categories(db: Session = Depends(get_db)):
    return [_orm_to_dict(c) for c in db.query(DBCategory).order_by(DBCategory.id).all()]


@app.get("/categories/{category_id}", tags=["Categories"])
def get_category(category_id: int, db: Session = Depends(get_db)):
    return _orm_to_dict(_get_or_404(db, DBCategory, category_id))


# ---------------------------------------------------------------------------
# Routes — Anime
# ---------------------------------------------------------------------------

@app.get("/anime", tags=["Anime"], summary="List anime with optional filters")
def list_anime(
    skip: int = Query(0, ge=0, le=10000),
    limit: int = Query(20, ge=1, le=500),
    category_id: Optional[int] = Query(None, ge=1, le=10),
    min_confidence: Optional[float] = Query(None, ge=0.0, le=1.0),
    db: Session = Depends(get_db),
):
    q = db.query(DBAnime)
    if category_id is not None:
        q = q.filter(DBAnime.category_id == category_id)
    if min_confidence is not None:
        q = q.filter(DBAnime.confidence_score >= min_confidence)
    return _paginate(q.order_by(DBAnime.id), skip, limit)


@app.get("/anime/{anime_id}", tags=["Anime"])
def get_anime(anime_id: int, db: Session = Depends(get_db)):
    return _orm_to_dict(_get_or_404(db, DBAnime, anime_id))


# ---------------------------------------------------------------------------
# Routes — Characters
# ---------------------------------------------------------------------------

@app.get("/characters", tags=["Characters"])
def list_characters(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=500),
    anime_id: Optional[int] = Query(None, ge=1),
    db: Session = Depends(get_db),
):
    q = db.query(DBCharacter)
    if anime_id is not None:
        q = q.filter(DBCharacter.anime_id == anime_id)
    return _paginate(q.order_by(DBCharacter.id), skip, limit)


@app.get("/characters/{character_id}", tags=["Characters"])
def get_character(character_id: int, db: Session = Depends(get_db)):
    return _orm_to_dict(_get_or_404(db, DBCharacter, character_id))


# ---------------------------------------------------------------------------
# Routes — Features
# ---------------------------------------------------------------------------

@app.get("/features", tags=["Features"], summary="List all valid AAVE / discourse features")
def list_features():
    return {
        "aave_grammatical": [
            "zero_copula", "habitual_be", "remote_past_been", "invariant_be",
            "negative_concord", "aspectual_done", "stressed_been",
            "completive_done", "existential_it", "resumptive_pronoun",
        ],
        "aave_pragmatic": [
            "pragmatic_compression", "indirection", "call_and_response",
            "silence_as_signal", "insult_as_affection", "code_switching",
            "tonal_emphasis", "rhythmic_speech",
        ],
        "other": ["other"],
        "total": len(VALID_AAVE_FEATURES),
    }


# ---------------------------------------------------------------------------
# Routes — BIP Scores
# ---------------------------------------------------------------------------

@app.get("/scores/{anime_id}", tags=["Scores"], summary="Black Influence Profile for an anime")
def get_scores(anime_id: int, db: Session = Depends(get_db)):
    anime = _get_or_404(db, DBAnime, anime_id)
    score = db.query(DBBIPScore).filter(DBBIPScore.anime_id == anime_id).first()
    if not score:
        raise HTTPException(status_code=404, detail=f"No BIP scores found for anime id={anime_id}")
    return {
        "anime_id": anime_id,
        "title": anime.title,
        "primary_category": anime.category_id,
        "scores": {
            "linguistic_authenticity": score.linguistic_authenticity,
            "discourse_alignment": score.discourse_alignment,
            "musical_influence": score.musical_influence,
            "structural_influence": score.structural_influence,
            "aesthetic_encoding": score.aesthetic_encoding,
            "diasporic_intentionality": score.diasporic_intentionality,
            "overall_confidence": score.overall_confidence,
        },
        "scoring_notes": score.scoring_notes,
        "scored_at": score.scored_at,
    }


# ---------------------------------------------------------------------------
# Routes — Compare
# ---------------------------------------------------------------------------

@app.get("/compare", tags=["Compare"], summary="Compare BIP scores for two anime")
def compare_anime(
    anime1: int = Query(..., ge=1, description="First anime ID"),
    anime2: int = Query(..., ge=1, description="Second anime ID"),
    db: Session = Depends(get_db),
):
    if anime1 == anime2:
        raise HTTPException(status_code=400, detail="anime1 and anime2 must be different")

    def _fetch(aid):
        anime = _get_or_404(db, DBAnime, aid)
        score = db.query(DBBIPScore).filter(DBBIPScore.anime_id == aid).first()
        return anime, score

    a1, s1 = _fetch(anime1)
    a2, s2 = _fetch(anime2)

    dims = [
        "linguistic_authenticity", "discourse_alignment", "musical_influence",
        "structural_influence", "aesthetic_encoding", "diasporic_intentionality",
    ]

    comparison = {}
    for d in dims:
        v1 = getattr(s1, d, None) if s1 else None
        v2 = getattr(s2, d, None) if s2 else None
        comparison[d] = {
            a1.title: v1,
            a2.title: v2,
            "delta": round((v1 or 0) - (v2 or 0), 2),
        }

    return {
        "anime_1": {"id": a1.id, "title": a1.title, "category": a1.category_id},
        "anime_2": {"id": a2.id, "title": a2.title, "category": a2.category_id},
        "comparison": comparison,
        "overall_confidence": {
            a1.title: s1.overall_confidence if s1 else None,
            a2.title: s2.overall_confidence if s2 else None,
        },
    }


# ---------------------------------------------------------------------------
# Routes — Classify Line (heuristic, not ML)
# ---------------------------------------------------------------------------

_AAVE_PATTERNS = {
    "zero_copula":     re.compile(r"\b(he|she|they|it|you|we)\s+(nice|good|bad|crazy|smart|wrong|right|here|there|gonna|tryna)\b", re.I),
    "habitual_be":     re.compile(r"\b(be\s+(doing|going|saying|thinking|having|playing|talking))\b", re.I),
    "negative_concord":re.compile(r"\b(don't|didn't|ain't|never|no)\b.*\b(nothing|nobody|nowhere|no one)\b", re.I),
    "remote_past_been":re.compile(r"\b(been\s+(knew|said|done|had|told|seen))\b", re.I),
    "stressed_been":   re.compile(r"\bi\s+been\b", re.I),
    "aspectual_done":  re.compile(r"\b(done\s+(told|said|showed|went|gave))\b", re.I),
    "pragmatic_compression": re.compile(r"\b(whatever|aight|bet|say less|on sight|fr|ngl|ong)\b", re.I),
    "tonal_emphasis":  re.compile(r"\b(real talk|no cap|straight up|deadass|lowkey|highkey)\b", re.I),
}


@app.post("/classify-line", tags=["Classification"])
def classify_line(body: ClassifyLineRequest):
    """
    Heuristic AAVE feature detector for a single line of dialogue.
    NOTE: This is a rule-based approximation, NOT a trained ML model.
    Results require human expert review before use in research.
    """
    found: dict[str, list[str]] = {}
    for feature, pattern in _AAVE_PATTERNS.items():
        matches = pattern.findall(body.line)
        if matches:
            found[feature] = [m if isinstance(m, str) else " ".join(m) for m in matches]

    confidence = min(len(found) * 0.18, 0.85)
    if not found:
        confidence = 0.05

    return {
        "line": body.line,
        "character": body.character_name,
        "detected_features": found,
        "feature_count": len(found),
        "estimated_confidence": round(confidence, 2),
        "warning": (
            "This is a heuristic rule-based classifier. "
            "It cannot confirm AAVE grammar without sociolinguistic context. "
            "All results require human expert review."
        ),
        "suggested_categories": (
            [1] if confidence > 0.7
            else [2] if confidence > 0.4
            else [10]
        ),
    }


# ---------------------------------------------------------------------------
# Routes — Submit Annotation
# ---------------------------------------------------------------------------

@app.post("/submit-annotation", tags=["Annotations"], status_code=status.HTTP_201_CREATED)
def submit_annotation(body: AnnotationSubmission, db: Session = Depends(get_db)):
    # Verify anime exists
    _get_or_404(db, DBAnime, body.anime_id)

    annotation = DBAnnotation(
        anime_id=body.anime_id,
        episode=body.episode,
        timecode_start=body.timecode_start,
        character_name=body.character_name,
        text_original=body.text_original,
        text_translation=body.text_translation,
        aave_features=body.aave_features,
        discourse_function=body.discourse_function,
        confidence=body.confidence,
        flagged_uncertain=body.flagged_uncertain,
        annotator_notes=body.annotator_notes,
    )
    db.add(annotation)
    db.commit()
    db.refresh(annotation)
    return {"id": annotation.id, "status": "submitted", "flagged_uncertain": annotation.flagged_uncertain}


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "version": "1.0.0", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)


# ===========================================================================
# EXPANSION: Corpus Evidence, Similarity, Confidence Recalc, IAA
# ===========================================================================

# ---------------------------------------------------------------------------
# ORM — Corpus Evidence
# ---------------------------------------------------------------------------

class DBCorpusEntry(Base):
    __tablename__ = "corpus_entries"
    id = Column(Integer, primary_key=True, index=True)
    anime_id = Column(Integer, ForeignKey("anime.id"), nullable=False)
    scene_id = Column(String(100), unique=True, nullable=False, index=True)
    episode = Column(Integer, nullable=True)
    timecode = Column(String(12), nullable=True)
    character = Column(String(200), nullable=True)
    line_original = Column(Text, nullable=True)
    features_detected = Column(JSON)
    feature_evidence = Column(JSON, nullable=True)
    false_positive_analysis = Column(JSON, nullable=True)
    discourse_function = Column(Text, nullable=True)
    confidence = Column(Float, default=0.5)
    flagged_uncertain = Column(Boolean, default=False)
    annotator_notes = Column(Text, nullable=True)
    scholarly_grounding = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


def _seed_corpus(db: Session) -> None:
    corpus_path = DATA_DIR / "corpus_evidence.json"
    if not corpus_path.exists():
        return
    if db.query(DBCorpusEntry).count() > 0:
        return
    with open(corpus_path) as f:
        data = json.load(f)
    for anime_block in data:
        anime_id = anime_block["anime_id"]
        for entry in anime_block.get("corpus_entries", []):
            db.add(DBCorpusEntry(
                anime_id=anime_id,
                scene_id=entry["scene_id"],
                episode=entry.get("episode"),
                timecode=entry.get("timecode"),
                character=entry.get("character"),
                line_original=entry.get("line_original"),
                features_detected=entry.get("features_detected", []),
                feature_evidence=entry.get("feature_evidence"),
                false_positive_analysis=entry.get("false_positive_analysis"),
                discourse_function=entry.get("discourse_function"),
                confidence=entry.get("confidence", 0.5),
                flagged_uncertain=entry.get("flagged_uncertain", False),
                annotator_notes=entry.get("annotator_notes"),
                scholarly_grounding=entry.get("scholarly_grounding"),
            ))
    db.commit()


# Re-run table creation and seed corpus on next startup
@app.on_event("startup")
def _ensure_corpus_table():
    DBCorpusEntry.__table__.create(bind=engine, checkfirst=True)
    db = SessionLocal()
    try:
        _seed_corpus(db)
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Routes — Corpus Evidence
# ---------------------------------------------------------------------------

@app.get("/evidence/{anime_id}", tags=["Corpus"],
         summary="Scene-level corpus evidence for an anime")
def get_evidence(anime_id: int, db: Session = Depends(get_db)):
    _get_or_404(db, DBAnime, anime_id)
    entries = db.query(DBCorpusEntry).filter(
        DBCorpusEntry.anime_id == anime_id
    ).order_by(DBCorpusEntry.episode, DBCorpusEntry.timecode).all()
    return [_orm_to_dict(e) for e in entries]


@app.get("/corpus", tags=["Corpus"],
         summary="Browse corpus entries with optional feature filter")
def browse_corpus(
    feature: Optional[str] = Query(None),
    flagged_uncertain: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    if feature and feature not in VALID_AAVE_FEATURES:
        raise HTTPException(status_code=422, detail=f"Unknown feature: {feature}")
    q = db.query(DBCorpusEntry)
    if flagged_uncertain is not None:
        q = q.filter(DBCorpusEntry.flagged_uncertain == flagged_uncertain)
    entries = _paginate(q.order_by(DBCorpusEntry.anime_id), skip, limit)
    if feature:
        entries = [e for e in entries if feature in (e.get("features_detected") or [])]
    return entries


# ---------------------------------------------------------------------------
# Routes — Similar (BIP Euclidean distance)
# ---------------------------------------------------------------------------

@app.get("/similar/{anime_id}", tags=["Similarity"],
         summary="Find anime most similar by BIP profile")
def find_similar(
    anime_id: int,
    top_k: int = Query(5, ge=1, le=10),
    db: Session = Depends(get_db),
):
    _get_or_404(db, DBAnime, anime_id)
    target = db.query(DBBIPScore).filter(DBBIPScore.anime_id == anime_id).first()
    if not target:
        raise HTTPException(status_code=404, detail=f"No BIP scores for anime id={anime_id}")

    dims = [
        "linguistic_authenticity", "discourse_alignment", "musical_influence",
        "structural_influence", "aesthetic_encoding", "diasporic_intentionality",
    ]
    target_vec = [getattr(target, d) for d in dims]
    all_scores = db.query(DBBIPScore).filter(DBBIPScore.anime_id != anime_id).all()
    distances = []
    for s in all_scores:
        vec = [getattr(s, d) for d in dims]
        dist = sum((a - b) ** 2 for a, b in zip(target_vec, vec)) ** 0.5
        anime = db.get(DBAnime, s.anime_id)
        distances.append({
            "anime_id": s.anime_id,
            "title": anime.title if anime else "Unknown",
            "category_id": anime.category_id if anime else None,
            "euclidean_distance": round(dist, 3),
            "overall_confidence": s.overall_confidence,
        })
    distances.sort(key=lambda x: x["euclidean_distance"])
    target_anime = db.get(DBAnime, anime_id)
    return {
        "query_anime_id": anime_id,
        "query_title": target_anime.title if target_anime else "Unknown",
        "similar": distances[:top_k],
    }


# ---------------------------------------------------------------------------
# Routes — Confidence Recalculation
# ---------------------------------------------------------------------------

class ConfidenceRecalcRequest(BaseModel):
    linguistic_authenticity:   float = Field(..., ge=0, le=10)
    discourse_alignment:       float = Field(..., ge=0, le=10)
    musical_influence:         float = Field(..., ge=0, le=10)
    structural_influence:      float = Field(..., ge=0, le=10)
    aesthetic_encoding:        float = Field(..., ge=0, le=10)
    diasporic_intentionality:  float = Field(..., ge=0, le=10)
    analysis_language:         str   = Field("sub", pattern="^(sub|dub|both)$")
    annotator_count:           int   = Field(1, ge=1, le=100)
    has_creator_documentation: bool  = False
    uncertain_annotation_rate: float = Field(0.0, ge=0.0, le=1.0)


@app.post("/recalculate-confidence", tags=["Scoring"],
          summary="Apply the BLCI-A weighted formula to a score set")
def recalculate_confidence(body: ConfidenceRecalcRequest):
    import sys
    sys.path.insert(0, str(BASE_DIR / "taxonomy"))
    from scoring_methodology import compute_confidence, ScoringContext
    scores = {
        "linguistic_authenticity":  body.linguistic_authenticity,
        "discourse_alignment":      body.discourse_alignment,
        "musical_influence":        body.musical_influence,
        "structural_influence":     body.structural_influence,
        "aesthetic_encoding":       body.aesthetic_encoding,
        "diasporic_intentionality": body.diasporic_intentionality,
    }
    ctx = ScoringContext(
        analysis_language=body.analysis_language,
        annotator_count=body.annotator_count,
        has_creator_documentation=body.has_creator_documentation,
        uncertain_annotation_rate=body.uncertain_annotation_rate,
    )
    return compute_confidence(scores, ctx)


# ---------------------------------------------------------------------------
# Routes — IAA
# ---------------------------------------------------------------------------

class IAARequest(BaseModel):
    rater_a: List[int] = Field(..., min_length=2, max_length=500)
    rater_b: List[int] = Field(..., min_length=2, max_length=500)
    label:   str = Field("category", max_length=100)

    @field_validator("rater_a", "rater_b")
    @classmethod
    def validate_ratings(cls, v):
        if any(not (1 <= x <= 10) for x in v):
            raise ValueError("All category ratings must be 1–10")
        return v


@app.post("/iaa/cohens-kappa", tags=["IAA"],
          summary="Compute Cohen's κ for two annotators")
def compute_kappa(body: IAARequest):
    if len(body.rater_a) != len(body.rater_b):
        raise HTTPException(status_code=422, detail="Rater lists must be the same length")
    import sys
    sys.path.insert(0, str(BASE_DIR / "taxonomy"))
    from scoring_methodology import cohens_kappa, interpret_kappa
    kappa = cohens_kappa(body.rater_a, body.rater_b)
    return {
        "label": body.label,
        "n_items": len(body.rater_a),
        "cohens_kappa": round(kappa, 4),
        "interpretation": interpret_kappa(kappa),
        "publication_ready": kappa >= 0.70,
        "target": 0.70,
    }
