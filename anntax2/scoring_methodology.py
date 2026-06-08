"""
BLCI-A Confidence Scoring Methodology
======================================
Weighted formula that converts BIP dimension scores into a reproducible
Overall Confidence Score. This module is the single source of truth for
all confidence calculations in the BLCI-A framework.

Design rationale
----------------
Confidence is NOT a simple average of dimension scores. Each dimension
contributes differently to evidentiary certainty:

  - Linguistic Authenticity carries the most weight because grammatical
    AAVE is the most objectively verifiable dimension (rule-governed,
    corpus-attestable, cross-annotator reliable).

  - Discourse Alignment is second because discourse patterns have
    established scholarly descriptions (Smitherman 1977; Morgan 2002;
    Gates 1988) but require more interpretive context than grammar.

  - Musical Influence is third because it requires compositional analysis
    and documented source attribution.

  - Structural Influence and Aesthetic Encoding are weighted lower because
    they are more interpretive and depend heavily on annotator judgment.

  - Diasporic Intentionality is weighted lowest dimensionally, but acts as
    a MULTIPLIER: when creator intent is confirmed (score ≥ 7), overall
    confidence gets a +0.05 bonus; when intentionality is absent (score
    ≤ 2), a −0.05 penalty applies.

Penalty deductions (applied after weighted sum)
------------------------------------------------
  - Sub-only analysis with no dub comparison:  −0.05
  - Single annotator (no IAA measurement):     −0.05
  - No creator documentation available:        −0.03
  - Uncertain flag rate > 30% of annotations:  −0.05
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Dimension weights (must sum to 1.0)
# ---------------------------------------------------------------------------

DIMENSION_WEIGHTS: dict[str, float] = {
    "linguistic_authenticity":  0.30,
    "discourse_alignment":      0.25,
    "musical_influence":        0.15,
    "structural_influence":     0.15,
    "aesthetic_encoding":       0.10,
    "diasporic_intentionality": 0.05,
}

assert abs(sum(DIMENSION_WEIGHTS.values()) - 1.0) < 1e-9, (
    "Dimension weights must sum to 1.0"
)


# ---------------------------------------------------------------------------
# Penalty / bonus constants
# ---------------------------------------------------------------------------

PENALTY_SUB_ONLY              = -0.05   # no dub comparison
PENALTY_SINGLE_ANNOTATOR      = -0.05   # no IAA measurement
PENALTY_NO_CREATOR_DOCS       = -0.03   # creator intent unverifiable
PENALTY_HIGH_UNCERTAIN_RATE   = -0.05   # >30% annotations flagged uncertain
BONUS_CREATOR_INTENTIONALITY  = +0.05   # diasporic_intentionality score ≥ 7
MALUS_NO_INTENTIONALITY       = -0.05   # diasporic_intentionality score ≤ 2


# ---------------------------------------------------------------------------
# Data class for scoring context
# ---------------------------------------------------------------------------

@dataclass
class ScoringContext:
    """
    Non-dimensional metadata that affects the final confidence score.
    All boolean flags default to the conservative (penalty-attracting) value
    so that an incomplete submission is penalized rather than rewarded.
    """
    analysis_language: str = "sub"          # "sub" | "dub" | "both"
    annotator_count: int = 1
    has_creator_documentation: bool = False
    uncertain_annotation_rate: float = 0.0  # 0.0–1.0
    iaa_kappa: Optional[float] = None       # Cohen's κ or Krippendorff's α


# ---------------------------------------------------------------------------
# Core formula
# ---------------------------------------------------------------------------

def compute_confidence(
    scores: dict[str, float],
    context: Optional[ScoringContext] = None,
) -> dict:
    """
    Compute the Overall Confidence Score for a BIP score set.

    Parameters
    ----------
    scores : dict mapping dimension name → float (0–10)
        Must include all six BLCI-A dimensions.
    context : ScoringContext, optional
        Methodological metadata. If None, all penalties apply.

    Returns
    -------
    dict with:
        weighted_sum     : raw weighted sum before penalties (0.0–1.0)
        penalties        : list of (label, value) applied
        bonuses          : list of (label, value) applied
        final_confidence : clipped to [0.0, 1.0]
        formula_trace    : human-readable calculation trace
    """
    # Validate inputs
    missing = set(DIMENSION_WEIGHTS) - set(scores)
    if missing:
        raise ValueError(f"Missing BIP dimensions: {missing}")

    for dim, val in scores.items():
        if dim in DIMENSION_WEIGHTS and not (0.0 <= val <= 10.0):
            raise ValueError(f"Score for '{dim}' must be 0–10, got {val}")

    ctx = context or ScoringContext()

    # 1. Weighted sum (normalise each 0–10 score to 0–1)
    weighted_sum = sum(
        (scores[dim] / 10.0) * weight
        for dim, weight in DIMENSION_WEIGHTS.items()
    )

    trace_lines = [
        "=== Confidence Formula Trace ===",
        f"{'Dimension':<28} {'Score':>6} {'Weight':>8} {'Contribution':>14}",
        "-" * 60,
    ]
    for dim, weight in DIMENSION_WEIGHTS.items():
        contrib = (scores[dim] / 10.0) * weight
        trace_lines.append(
            f"{dim:<28} {scores[dim]:>6.2f} {weight:>8.2f} {contrib:>14.4f}"
        )
    trace_lines.append("-" * 60)
    trace_lines.append(f"{'Weighted sum':<44} {weighted_sum:>14.4f}")

    # 2. Penalties
    penalties: list[tuple[str, float]] = []
    bonuses:   list[tuple[str, float]] = []

    if ctx.analysis_language == "sub":
        penalties.append(("sub_only_no_dub_comparison", PENALTY_SUB_ONLY))

    if ctx.annotator_count < 2:
        penalties.append(("single_annotator_no_iaa", PENALTY_SINGLE_ANNOTATOR))

    if not ctx.has_creator_documentation:
        penalties.append(("no_creator_documentation", PENALTY_NO_CREATOR_DOCS))

    if ctx.uncertain_annotation_rate > 0.30:
        penalties.append(("high_uncertain_annotation_rate", PENALTY_HIGH_UNCERTAIN_RATE))

    # 3. Intentionality modifier
    dias_score = scores["diasporic_intentionality"]
    if dias_score >= 7.0:
        bonuses.append(("creator_intentionality_confirmed", BONUS_CREATOR_INTENTIONALITY))
    elif dias_score <= 2.0:
        penalties.append(("no_intentionality_evidence", MALUS_NO_INTENTIONALITY))

    total_adjustment = sum(v for _, v in penalties) + sum(v for _, v in bonuses)
    final = max(0.0, min(1.0, weighted_sum + total_adjustment))

    trace_lines.append("")
    if bonuses:
        for label, val in bonuses:
            trace_lines.append(f"  BONUS  {label}: +{val:.2f}")
    for label, val in penalties:
        trace_lines.append(f"  PENALTY {label}: {val:.2f}")
    trace_lines.append(f"\nFinal confidence (clipped 0–1): {final:.4f}")

    return {
        "weighted_sum": round(weighted_sum, 4),
        "penalties": penalties,
        "bonuses": bonuses,
        "total_adjustment": round(total_adjustment, 4),
        "final_confidence": round(final, 4),
        "formula_trace": "\n".join(trace_lines),
    }


# ---------------------------------------------------------------------------
# IAA helpers
# ---------------------------------------------------------------------------

def cohens_kappa(rater_a: list[int], rater_b: list[int]) -> float:
    """
    Compute Cohen's κ for two raters on categorical labels.

    Parameters
    ----------
    rater_a, rater_b : lists of integer category IDs (1–10), same length.

    Returns
    -------
    float : κ ∈ [−1, 1]; target for publication is κ ≥ 0.70.
    """
    if len(rater_a) != len(rater_b):
        raise ValueError("Both raters must have the same number of ratings")
    if len(rater_a) == 0:
        raise ValueError("Rating lists cannot be empty")

    n = len(rater_a)
    categories = sorted(set(rater_a) | set(rater_b))
    k = len(categories)
    cat_index = {c: i for i, c in enumerate(categories)}

    # Observed agreement
    p_o = sum(a == b for a, b in zip(rater_a, rater_b)) / n

    # Expected agreement
    counts_a = [rater_a.count(c) / n for c in categories]
    counts_b = [rater_b.count(c) / n for c in categories]
    p_e = sum(counts_a[i] * counts_b[i] for i in range(k))

    if abs(1.0 - p_e) < 1e-10:
        return 1.0  # perfect agreement, avoid division by zero

    return (p_o - p_e) / (1.0 - p_e)


def krippendorffs_alpha(
    ratings: list[list[Optional[float]]],
    level: str = "ordinal",
) -> float:
    """
    Simplified Krippendorff's α for ordinal or interval data.
    Supports missing data (None values are ignored in pairwise calculations).

    Parameters
    ----------
    ratings : list of lists — each inner list is one rater's scores.
              ratings[rater][item]. Use None for missing ratings.
    level   : "ordinal" or "interval"

    Returns
    -------
    float : α ∈ [−1, 1]; target ≥ 0.70 for publication.
    """
    n_raters = len(ratings)
    if n_raters < 2:
        raise ValueError("Need at least 2 raters for Krippendorff's α")

    n_items = len(ratings[0])
    if any(len(r) != n_items for r in ratings):
        raise ValueError("All raters must have the same number of items")

    # Collect all observed (rater, item, value) triples (skip None)
    pairs_observed = []  # (v_i, v_j) for same item
    all_values = []

    for item in range(n_items):
        item_vals = [ratings[r][item] for r in range(n_raters)
                     if ratings[r][item] is not None]
        all_values.extend(item_vals)
        # All pairwise disagreements for this item
        for i in range(len(item_vals)):
            for j in range(i + 1, len(item_vals)):
                pairs_observed.append((item_vals[i], item_vals[j]))

    if not pairs_observed:
        return float("nan")

    def metric(v1, v2):
        if level == "interval":
            return (v1 - v2) ** 2
        else:  # ordinal — rank-based
            return (v1 - v2) ** 2  # simplified; full ordinal uses cumulative ranks

    # Observed disagreement
    d_o = sum(metric(v1, v2) for v1, v2 in pairs_observed) / len(pairs_observed)

    # Expected disagreement (over all value pairs)
    pairs_expected = [
        (all_values[i], all_values[j])
        for i in range(len(all_values))
        for j in range(i + 1, len(all_values))
    ]
    if not pairs_expected:
        return float("nan")
    d_e = sum(metric(v1, v2) for v1, v2 in pairs_expected) / len(pairs_expected)

    if abs(d_e) < 1e-10:
        return 1.0

    return 1.0 - (d_o / d_e)


def interpret_kappa(kappa: float) -> str:
    """Landis & Koch (1977) interpretation bands."""
    if kappa >= 0.81:  return "Almost perfect agreement (publication-ready)"
    if kappa >= 0.61:  return "Substantial agreement (acceptable for publication)"
    if kappa >= 0.41:  return "Moderate agreement (revise annotation protocol)"
    if kappa >= 0.21:  return "Fair agreement (significant revision needed)"
    if kappa >= 0.00:  return "Slight agreement (framework requires restructuring)"
    return "Poor agreement (negative kappa — systematic disagreement)"


# ---------------------------------------------------------------------------
# Demo / self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    # Example: The Boondocks
    boondocks_scores = {
        "linguistic_authenticity":  9.5,
        "discourse_alignment":      9.0,
        "musical_influence":        7.0,
        "structural_influence":     8.5,
        "aesthetic_encoding":       8.0,
        "diasporic_intentionality": 9.5,
    }
    ctx = ScoringContext(
        analysis_language="dub",
        annotator_count=1,
        has_creator_documentation=True,
        uncertain_annotation_rate=0.02,
    )
    result = compute_confidence(boondocks_scores, ctx)
    print(result["formula_trace"])
    print(f"\nFinal: {result['final_confidence']}")

    # IAA demo
    rater_a = [1, 1, 4, 2, 10, 10, 9, 6]
    rater_b = [1, 2, 4, 2, 10,  9, 9, 7]
    kappa = cohens_kappa(rater_a, rater_b)
    print(f"\nCohen's κ = {kappa:.3f} — {interpret_kappa(kappa)}")
