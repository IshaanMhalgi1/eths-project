# Annotator Guidelines: ETHS Human Relevance Judgments

## Purpose
You are helping evaluate a historical newspaper search system (ETHS) by judging whether retrieved documents are **topically relevant** to a given query. Your judgments will create a gold-standard test set that is **not biased toward lexical matching** (unlike the current automatic qrels).

## Blind Annotation — Important

Judge each document **on its own content**, in isolation from how it was retrieved.

- Retriever names and scores are **hidden** in the interface. They are hidden deliberately: seeing which retriever produced a document can anchor your judgment and corrupt the ground truth.
- **Candidate order is randomized** and carries no signal. A document appearing first is not more likely to be relevant.
- Do not try to infer which retriever produced a document, and do not let impressions of "the system seems good/bad here" influence individual labels.
- Judge each document against the query on its own terms, as if you had found it yourself.

## Relevance Definition
**Judge topical relevance to the query's subject matter, NOT whether the query's exact words appear in the document.**

- A document about "oak timber sales" in 1812 is **NOT** relevant to "War of 1812 navy battles" just because both mention "1812".
- A document about "Kentucky land disputes" in 1814 is **NOT** relevant to "Treaty of Ghent 1814" just because both mention "1814".
- A document mentioning the word "after" is **NOT** relevant to a query containing "after 1805" unless the document's actual date/content is temporally consistent with the query's intent.

## Relevance Scale (3-Point)

| Score | Label | Description |
|-------|-------|-------------|
| **2** | **Relevant** | Document substantively addresses the query's topic. Would be a good answer. |
| **1** | **Partially Relevant** | Document touches on the topic tangentially, mentions related entities/events, or provides useful context but doesn't directly answer. |
| **0** | **Not Relevant** | Document is about a different topic, or only matches on incidental words (dates, common words like "after/since/before"). |

## Temporal Relevance Instructions

### If the query has an EXPLICIT YEAR (e.g., "obituaries deaths 1806")
- **Relevant (2)**: Document's actual publication date or historical content date is 1806 (or very close, e.g., 1805-1807 for obituaries published shortly after death).
- **Partially (1)**: Document is from the right general period (1800-1810) but not the specific year.
- **Not Relevant (0)**: Document is from a different year/decade, OR only mentions "1806" as a passing reference (e.g., "since 1806" in an 1820 document).

### If the query has a RANGE (e.g., "political news congress 1800 to 1805")
- **Relevant (2)**: Document's date falls within 1800-1805 AND content is about Congress/politics.
- **Partially (1)**: Document's date is in range but content is marginally political; OR content is political but date is slightly outside range (1799, 1806).
- **Not Relevant (0)**: Document's date is outside 1800-1805 with no political content, OR only matches "congress" incidentally.

### If the query uses BEFORE/AFTER (e.g., "shipping port arrivals after 1805")
- **Relevant (2)**: Document's date is >1805 AND content is about shipping/port arrivals.
- **Partially (1)**: Document's date is >1805 but content is only tangentially about shipping; OR document is about shipping but date is 1805 or earlier.
- **Not Relevant (0)**: Document's date ≤1805 with no shipping content, OR document merely contains the word "after" / "since" / "before" without actual temporal consistency.

### If the query uses a PERIOD NAME (e.g., "European war news Jeffersonian Era")
- **Relevant (2)**: Document's date falls within ~1801-1809 AND content is about European wars.
- **Partially (1)**: Document is from the era but not about European wars; OR about European wars but from slightly outside the era.
- **Not Relevant (0)**: Document is from a different era, OR only matches "war" / "European" incidentally.

### If the query has NO TEMPORAL TERMS (e.g., "strayed horse reward advertisement")
- **Ignore dates entirely**. Judge purely on topical relevance to strayed horse ads.
- A strayed horse ad from 1803 and one from 1850 are both fully relevant.

## Common Traps to Avoid

| Trap | Example | Correct Judgment |
|------|---------|------------------|
| **Lexical date matching** | Query: "after 1805" → Doc from 1820 saying "since 1805, trade has grown" | **0** — Doc date is 1820, not "after 1805" in the query's intent sense |
| **Word overlap** | Query: "War of 1812" → Doc: "1812 oak timber sale" | **0** — Different topic |
| **Entity name only** | Query: "Treaty of Ghent" → Doc mentions "Ghent" as a city in Belgium in 1815 | **0** or **1** — Not about the treaty |
| **Common stopwords** | Query: "since 1802" → Doc: "medicines sold since 1802" (actually from 1820) | **0** — "since" is a temporal marker word, not evidence of document date |

## Worked Examples

### Example 1: Clearly Relevant (Score 2)
**Query**: "obituaries deaths 1806"  
**Document** (pub_year=1806, text="Died yesterday, Mr. John Smith, aged 45... funeral Tuesday...")  
**Judgment**: 2 — Document is an obituary from 1806, directly matches query intent.

### Example 2: Clearly Irrelevant (Score 0)
**Query**: "War of 1812 navy battles"  
**Document** (pub_year=1812, text="For sale: prime oak timber, 1812 crop, suitable for shipbuilding...")  
**Judgment**: 0 — Document is a timber advertisement from 1812. Mentions "1812" and "shipbuilding" but is NOT about navy battles.

### Example 3: Borderline/Partial (Score 1)
**Query**: "political news congress 1800 to 1805"  
**Document** (pub_year=1804, text="The Congress convened yesterday. Also, a new bakery opened on Main St...")  
**Judgment**: 1 — Document is from 1804 and mentions Congress, but the content is mostly about a bakery. Tangential political relevance.

### Example 4: Temporal Trap (Score 0)
**Query**: "shipping port arrivals after 1805"  
**Document** (pub_year=1820, text="Trade has flourished since 1805. Current arrivals include...")  
**Judgment**: 0 — Document is from 1820. The phrase "since 1805" is a linguistic marker, not evidence the document itself is from the "after 1805" period in the query's intent.

### Example 5: No Temporal Query (Score 2)
**Query**: "strayed horse reward advertisement"  
**Document** (pub_year=1850, text="STRAYED: A bay mare, 5 years old... Reward $10...")  
**Judgment**: 2 — Perfect topical match. Date (1850) is irrelevant because query has no temporal constraint.

## Annotation Process

1. **Read the query** and understand its topical intent and any temporal constraints.
2. **Read each candidate document** fully (text + metadata).
3. **Assign a score (0, 1, or 2)** based on the definitions above.
4. **Add notes** if the decision was difficult or you want to flag something.
5. **Do not discuss with the other annotator** until after both have completed all judgments independently.

## Inter-Annotator Agreement
After both annotators finish, we will compute Cohen's kappa. Low agreement on specific queries will be flagged for discussion/reconciliation.

## Questions?
If unsure about a specific case, err on the side of **Partially Relevant (1)** and add a note explaining your uncertainty. The reconciliation step will resolve disagreements.