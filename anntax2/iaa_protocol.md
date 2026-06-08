# BLCI-A Inter-Annotator Agreement Protocol
## Establishing Replicability for the Black Linguistic and Cultural Influence Taxonomy

Version 1.0 | Required before publication submission

---

## Why IAA Is Required

A framework is only as strong as its ability to produce consistent results across different annotators. If Researcher A classifies *Gachiakuta* as Category II and Researcher B classifies it as Category VI, the framework has not established classification criteria that are clear enough to guide independent researchers.

The BLCI-A framework targets **Cohen's κ ≥ 0.70** ("substantial agreement") across all classification dimensions before publication. The confidence formula in `taxonomy/scoring_methodology.py` applies a **−0.05 penalty** to any score produced by a single annotator.

---

## IAA Study Design

### Minimum Requirements

| Parameter | Minimum | Target |
|-----------|---------|--------|
| Annotators | 3 | 5 |
| Titles per round | 10 | 19 |
| Scenes per title | 2 | 5 |
| IAA measure (primary) | Cohen's κ | Cohen's κ + Krippendorff's α |
| Target κ | 0.61 | ≥ 0.70 |

### Annotator Qualifications

Annotators should meet at least one of the following criteria:
- Graduate training in sociolinguistics with AAVE coursework
- Native or near-native AAVE speaker with linguistic awareness
- Published work in Black cultural studies, media studies, or anime studies
- Completion of the BLCI-A Annotator Training Program (see below)

### Annotator Training Program

Before blind classification, all annotators must:

1. **Read:** Green (2002) Ch. 1–3 (AAVE grammar overview)
2. **Read:** Smitherman (1977) Ch. 1–2 (Black discourse overview)
3. **Complete:** BLCI-A Annotation Guide (all 7 sections)
4. **Pass:** Calibration round (10 pre-annotated examples; must score ≥ 80% agreement with gold standard)
5. **Sign:** Annotator agreement confirming understanding of uncertainty flagging protocol

---

## Classification Task Protocol

### Round 1: Primary Category Assignment

Annotators independently assign each title a primary BLCI-A category (1–10).

**Instructions to annotators:**
> You will be shown a title, year, studio, and a sample of 3 scenes with dialogue (sub and dub where available). Using only the BLCI-A Annotation Guide and your training, assign the title to a primary category (1–10). You may assign up to 2 secondary categories. For each assignment, record your confidence (0.0–1.0) and note whether you flagged any scenes as uncertain.
>
> Do NOT consult the existing dataset scores. Do NOT discuss with other annotators before submitting your classification.

### Round 2: Feature-Level Annotation

For each scene presented, annotators identify which AAVE/discourse features are present, using only the feature codes in the Annotation Guide.

**IAA Measurement:** Krippendorff's α across all feature annotations (ordinal level).

### Round 3: BIP Scoring

Annotators assign BIP dimension scores (0–10) for each title.

**IAA Measurement:** Intraclass Correlation Coefficient (ICC) for continuous scores; Krippendorff's α for ordinal interpretation.

---

## IAA Results Template

```
BLCI-A IAA Study — Round [N]
Date: [YYYY-MM-DD]
Annotators: [N] (anonymized as A1, A2, ... AN)
Titles assessed: [list]

PRIMARY CATEGORY ASSIGNMENT
─────────────────────────────────────────────────────────
Title                   A1   A2   A3   A4   A5   κ
The Boondocks            1    1    1    1    1   1.00
Cowboy Bebop             4    4    3    4    4   0.84
Gachiakuta               2    2    6    2    2   0.71  ← FLAG: A3 disagreement
Naruto                  10   10   10   10   10   1.00
...

Overall κ (primary category): [value]
Interpretation: [Landis & Koch band]

FEATURE ANNOTATION (sample)
─────────────────────────────────────────────────────────
Scene: boondocks_s01e01_sc04
Feature             A1   A2   A3   A4   A5   Present?
zero_copula          Y    Y    Y    Y    Y    YES (κ=1.00)
habitual_be          Y    Y    Y    Y    N    YES (κ=0.82)
negative_concord     Y    Y    Y    Y    Y    YES (κ=1.00)

BIP DIMENSION SCORES (sample — The Boondocks)
─────────────────────────────────────────────────────────
Dimension               A1    A2    A3    A4    A5    Mean   ICC
linguistic_authenticity  9.5   9.5   9.0   9.5   9.0   9.3   0.91
discourse_alignment      9.0   9.0   8.5   9.0   8.5   8.8   0.87
musical_influence        7.0   6.5   7.5   7.0   7.0   7.0   0.82
structural_influence     8.5   8.0   8.5   8.5   8.0   8.3   0.84
aesthetic_encoding       8.0   7.5   8.0   8.5   7.5   7.9   0.79
diasporic_intentionality 9.5   9.5   9.5   9.5   9.5   9.5   0.99

Overall ICC: [value]
Krippendorff's α (BIP dimensions): [value]

DISAGREEMENT ANALYSIS
─────────────────────────────────────────────────────────
Systematic disagreements requiring protocol revision:
[List any κ < 0.61 items and proposed annotation guide revisions]

DECISION
─────────────────────────────────────────────────────────
[ ] Proceed to publication (overall κ ≥ 0.70)
[ ] Revise annotation protocol and repeat (κ 0.41–0.69)
[ ] Restructure framework (κ < 0.41)
```

---

## Disagreement Resolution Protocol

When annotators disagree (κ < 0.70 for a specific item):

1. **Convene discussion round:** Annotators explain their reasoning without seeing each other's scores
2. **Identify ambiguity source:** Is the disagreement in the annotation guide (unclear criteria) or in the evidence (unclear data)?
3. **Annotation guide revision:** If criteria are ambiguous, revise the guide and reclassify
4. **Flag for expert review:** If evidence is ambiguous, flag as `uncertain` and assign confidence ≤ 0.6
5. **Do not average:** Do not average disagreements into a middle score without resolving the source of disagreement

---

## IAA Status: v1.0 (Pre-Publication)

| Status | Value |
|--------|-------|
| IAA study completed | ❌ Not yet |
| Annotator count | 1 (current) |
| Confidence penalty applied | ✅ Yes (−0.05 to all scores) |
| Publication-ready | ❌ Pending IAA completion |

**Action item for v2.0:** Recruit minimum 3 annotators meeting qualifications above; complete Round 1 classification study; report κ in all published scores.

---

## Scoring Adjustments After IAA

Once IAA is measured:

1. Replace single-annotator scores with mean annotator scores
2. Remove the −0.05 single-annotator penalty from confidence calculations
3. If κ ≥ 0.70: report scores as publication-grade
4. If κ 0.61–0.69: report scores as preliminary with explicit IAA caveat
5. Append IAA results to each BIP score in the database

---

*IAA Protocol v1.0 — BLCI-A Research Framework*
