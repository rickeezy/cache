# BLCI-A Annotation Guide
## How to Classify Black Linguistic and Cultural Features in Anime

Version 1.0 | BLCI-A Research Framework

---

## FOUNDATIONAL PRINCIPLE

**AAVE (African American Vernacular English) is a rule-governed linguistic system.**

It is not slang. It is not broken English. It is not informal speech. It is a complete, historically documented, sociolinguistically studied language variety with its own morphology, syntax, phonology, and pragmatics. Classifying it correctly requires treating it with the same rigor you would apply to any other language system.

If you are uncertain, mark `flagged_uncertain: true` and note your uncertainty. A flagged annotation is more valuable than an incorrect confident one.

---

## PART 1 — GRAMMATICAL FEATURES

### 1.1 Zero Copula (`zero_copula`)

**What it is:** Deletion of the copula "is" or "are" in present-tense sentences.

**Grammar rule:** In AAVE, the copula can be deleted in positions where Standard American English (SAE) would contract it. Where SAE cannot contract, AAVE cannot delete.

**Correct examples:**
- "He *nice*" (SAE: "He is nice" / "He's nice")
- "They *ready*" (SAE: "They are ready")
- "She *gonna go*" (SAE: "She is going to go")

**NOT zero copula:**
- "I nice" — first person singular copula is not deleted in AAVE
- "He was nice" — past tense copula is not deleted in AAVE
- Sentence-final position: "That's what it *is*" — not deletable in final position

**Annotation note:** Always check whether SAE would allow contraction at the same position. If not, AAVE would not delete. Mark incorrect attributions as `flagged_uncertain`.

---

### 1.2 Habitual Be (`habitual_be`)

**What it is:** Use of uninflected "be" to mark a habitual, recurring, or ongoing state — not a momentary one.

**Grammar rule:** This is aspectual, not just copular. "She be tired" means "She is habitually/often tired" — not "She is tired right now."

**Correct examples:**
- "He *be* working late" (= He habitually works late)
- "They *be* saying stuff like that" (= They regularly say stuff like that)
- "The food *be* good there" (= The food is consistently good there)

**NOT habitual be:**
- "Just be yourself" — this is infinitival/imperative "be," not aspectual
- "Will be," "would be," "used to be" — these are SAE auxiliary constructions
- "Be quiet" — imperative

**Annotation note:** Context is essential. A single occurrence of "be" is not diagnostic. Look for multiple instances and confirm with context that a habitual reading is intended.

---

### 1.3 Remote Past Been (`remote_past_been`)

**What it is:** Stressed "been" (sometimes written "BIN") indicating an action or state that has been true for a long time — remote past tense.

**Examples:**
- "I *been* knew that" (= I have known that for a long time)
- "She *been* said she was leaving" (= She said she was leaving a long time ago)
- "He *been* ready" (= He has been ready for a while already)

**NOT remote past been:**
- "I've been waiting" — this is SAE present perfect, not AAVE remote past been
- "Been there, done that" — idiomatic SAE

**Annotation note:** Stress is phonologically marked in speech; in transcription, note whether the context implies long duration or remoteness. This feature is easily confused with SAE past perfect. Confirm by asking: does the utterance imply the action/state began and has continued over an extended period?

---

### 1.4 Negative Concord (`negative_concord`)

**What it is:** Multiple negative markers in a single clause, all contributing to a single negation. This is grammatically rule-governed — not a "double negative error."

**Examples:**
- "I don't know *nothing* about that" (= I know nothing about that)
- "She ain't *never* said *nothing* to *nobody*" (grammatically consistent)
- "We don't have *nowhere* to go"

**NOT a grammar error:** In many world languages, including Spanish, French, and Russian, negative concord is standard. In AAVE, it follows consistent rules. Do not annotate as an error.

**Annotation note:** Negative concord is extremely common and reliable as an AAVE marker. Multiple negative markers strengthens the diagnostic value.

---

## PART 2 — PRAGMATIC AND DISCOURSE FEATURES

### 2.1 Pragmatic Compression (`pragmatic_compression`)

**What it is:** The conveyance of complex social, emotional, or positional information in minimal words. The compression carries more meaning than the words alone would suggest.

**Examples:**
- "Whatever." (dismissal of an entire argument, assertion of non-engagement)
- "Aight." (acknowledgment that may or may not indicate agreement — context determines which)
- "Say less." (full understanding achieved; no further words needed)
- "That's on you." (complete moral assignment with no elaboration)

**Annotation protocol:**
1. Identify the compressed utterance
2. Describe what would need to be said in SAE to convey the same information
3. Note the social function (dismissal, agreement, challenge, warning, etc.)
4. Confidence is medium unless multiple examples appear in the work

---

### 2.2 Indirection (`indirection`)

**What it is:** The primary meaning is carried through what is NOT said, or through an oblique reference that functions as a direct statement in context.

**Examples:**
- A character pauses, sighs, and says nothing when asked a direct question — this IS communication
- "I mean... if that's what you want to do." (strong implicit disapproval without direct statement)
- Changing the subject in response to a question about something uncomfortable = deliberate avoidance as statement

**Annotation protocol:**
1. Document the scene context
2. Identify what is being communicated implicitly
3. Note why this should be read as intentional rather than awkward pacing
4. This feature is hard to annotate without scene-level context — never annotate from a single line

---

### 2.3 Call-and-Response (`call_and_response`)

**What it is:** A dialogic pattern rooted in African and African American oral, musical, and rhetorical traditions, where one speaker's statement invites or receives a completion, affirmation, or counter from another.

**In speech:**
- Speaker 1: "You know what I'm saying?"
- Speaker 2: "I hear you."

- Speaker 1: "We been through too much for this."
- Speaker 2: "Say it louder."

**In monologue/sermon-style speech:**
- Rhetorical questions that expect an internal response from the audience
- Building statements that invite completion

**Annotation note:** This pattern is most visible in group conversations, speeches, or moments of community building. It is NOT the same as generic dialogue; the structural rhythm of invitation-and-completion is the diagnostic feature.

---

### 2.4 Silence as Signal (`silence_as_signal`)

**What it is:** A deliberate pause, non-response, or silence that carries semantic content. The silence communicates something specific — not just absence of speech.

**Types:**
- **Refusal silence:** Declining to respond as a statement of contempt, dignity, or refusal
- **Knowing silence:** A pause that indicates the listener understands without requiring words
- **Grief silence:** Non-verbal communication of loss or trauma
- **Dominance silence:** A pause that asserts power or control

**Annotation protocol:**
1. Describe the scene context in detail
2. Identify what the silence communicates
3. Note what an alternative verbal response might have been
4. Confidence is medium — silence is highly context-dependent

**Warning:** Many anime use minimalism and pause for pacing or stylistic effect. Only annotate silence as a Black discourse feature when there is a specific communicative function and contextual evidence of Black discourse influence in the work.

---

### 2.5 Insult as Affection (`insult_as_affection`)

**What it is:** Confrontational, critical, or insulting language that functions as intimacy, affection, or relational calibration — not as genuine hostility. Related to the African American tradition of "the dozens" and friendly verbal sparring.

**Examples:**
- Close friends who routinely insult each other's appearance or intelligence as a sign of closeness
- A maternal figure who berates a child using language that would appear harsh out of context but encodes care
- Competitive verbal jousting that builds social bonds

**Annotation protocol:**
1. Identify the relational context (friends, family, community)
2. Confirm that the language is received as affection or play, not genuine offense
3. Note the register difference between surface content and relational function
4. Distinguish from genuine antagonism — the key is whether relationship is built or damaged by the exchange

---

## PART 3 — MUSICAL AND STRUCTURAL FEATURES

### 3.1 Musical Rhythm in Speech (`rhythmic_speech`)

**What it is:** Dialogue whose pacing, cadence, or rhythm mirrors Black musical structures — particularly hip-hop, jazz, or blues. This is a formal feature: the speech would work as lyrics or as jazz phrasing.

**Indicators:**
- Sentences that land on rhythmically strong positions
- Cadences that echo 16-bar or 12-bar structures
- Improvisation-style extended riffs on a single idea

**Annotation note:** This requires musical literacy. Consult with a music analyst if uncertain. Rhythmic speech is a high-confidence feature when present but is easily overclaimed.

---

### 3.2 Black Structural Influence (`structural_influence`)

**What it is:** The world-building, social structure, or narrative logic of the work reflects conditions historically associated with the Black experience: disposability, carceral logic, surveillance, survival economies, extrajudicial violence, the politics of recognition.

**Annotation protocol:**
1. Identify specific structural conditions in the fictional world
2. Name the historical Black parallel explicitly (e.g., "this mirrors post-Reconstruction Black Codes")
3. Note whether the creator has acknowledged this influence
4. Assign lower confidence when parallels are interpretive rather than documented

**Warning:** This is the most interpretively vulnerable category. Japanese creators drawing on their own social context may produce structural parallels to the Black experience without any Black influence. Mark uncertain when creator intent is unknown.

---

## PART 4 — FALSE POSITIVE INDICATORS

The following are frequently mistaken for Black influence and should be explicitly excluded:

| Signal | Why It's NOT diagnostic |
|--------|------------------------|
| Hip-hop music as background | Genre inclusion ≠ structural influence |
| High energy / intensity | Universal narrative technique |
| Underdog protagonist | Cross-cultural archetype |
| Poverty / struggle | Universal narrative condition |
| Dark skin tone | Visual coding ≠ Black identity |
| Rap lyrics in the soundtrack | May be borrowed genre, not cultural grounding |
| A single "yo" or "bruh" | Slang diffusion ≠ AAVE grammar |
| Fighting spirit / never giving up | Generic shonen narrative ≠ Black cultural influence |

---

## PART 5 — TRANSLATION AND DUB GUIDANCE

### Sub vs. Dub Analysis

Always note your analysis language. The English dub of a Japanese anime may:
- Introduce AAVE that has no equivalent in the original
- Remove AAVE-adjacent features in translation
- Add Black voice casting that affects register perception

**Best practice:**
- Analyze both sub and dub where possible
- Note discrepancies explicitly
- Give primary credit to the original language when they conflict
- The Boondocks is dub-only and therefore an exception to this principle

### Translation Loss

AAVE features in a translated or dubbed text may reflect:
- The translator/dubber's choices, not the source text
- A deliberate decision to localize Black cultural content
- An inadvertent register mismatch

When there is significant difference between sub and dub, lower your overall confidence score.

---

## PART 6 — CONFIDENCE SCORING GUIDE

| Score | Meaning |
|-------|---------|
| 0.90–1.00 | Multiple confirmed features, expert-reviewed, creator documentation available |
| 0.75–0.89 | Strong feature presence, no expert review yet, minor gaps |
| 0.60–0.74 | Good evidence but interpretive gaps or translation uncertainty |
| 0.45–0.59 | Possible but requires more evidence; flag for review |
| 0.30–0.44 | Speculative; do not publish without additional evidence |
| 0.00–0.29 | Not enough evidence; classify as uncertain or CAT-X |

**Always set `flagged_uncertain: true` when:**
- You are working from a dub only
- You cannot confirm grammatical structure vs. surface slang
- The creator's cultural background is unknown or contradicts the claimed influence
- A single feature is present without corroboration

---

## PART 7 — CITATION AND SCHOLARLY GROUNDING

Every annotation in a published research context should cite at least one of the following categories of support:

1. **Linguistic scholarship** — cite works on AAVE morphosyntax (e.g., Labov, Rickford, Green)
2. **Creator documentation** — interviews, statements, behind-the-scenes materials
3. **Cultural reception** — how Black audiences and Black critics received the work
4. **Comparative analysis** — comparison to confirmed cases in the same category

Annotations without scholarly grounding should be marked as preliminary and not used in quantitative analyses.

---

*End of Annotation Guide v1.0*
*BLCI-A Research Framework*
