with open('HUMAN_QRELS_VALIDATION.md', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace section 4 and 5 with INVALID banners
old_4_5 = """---

## 4. Corrected Results — Graded Metrics, No Threshold

nDCG@10 and MAP consume the raw 0/1/2 labels, so no arbitrary binarization is
involved. Recall@10 and MRR are shown for continuity and still use the ≥1.0
threshold.

| Ranker | nDCG@10 | MAP | Recall@10 | MRR |
|---|---|---|---|---|
| BM25 | 0.479 | 0.320 | 0.368 | 0.800 |
| **Dense** | **0.490** | **0.307** | **0.348** | **0.900** |
| Hybrid | 0.511 | 0.362 | 0.396 | 0.850 |
| Hybrid+Temporal | 0.482 | 0.328 | 0.362 | 0.775 |
| Hybrid+Metadata | 0.511 | 0.362 | 0.396 | 0.850 |
| Final | 0.514 | 0.351 | 0.416 | 0.775 |
| BM25+Temporal | 0.448 | 0.297 | 0.351 | 0.725 |
| Dense+Temporal | 0.494 | 0.294 | 0.339 | 0.900 |
| TemporalOnly | 0.398 | 0.270 | 0.318 | 0.725 |
| MetadataOnly | 0.479 | 0.320 | 0.368 | 0.800 |

---

## 5. Paired Bootstrap CIs on Every Contrast

Paired design: each resample draws queries with replacement and computes both
rankers' metric on the *same* resample, then takes the difference.
n = 10 queries, 20,000 resamples, 95% CI. `P(A>B)` is reported because it
degrades more gracefully than a p-value when the interval spans zero.

### nDCG@10

| Contrast | Δ | 95% CI | P(A>B) | Excludes 0? | MDE |
|---|---|---|---|---|---|
| BM25 vs Dense | −0.011 | [−0.187, +0.153] | 0.45 | no | 0.291 |
| Temporal gain over Hybrid | −0.028 | [−0.063, +0.003] | 0.04 | no | 0.056 |
| Temporal gain over BM25 | +0.003 | [−0.048, +0.076] | 0.51 | no | 0.108 |
| Final vs BM25 | +0.035 | [−0.012, +0.098] | 0.90 | no | 0.097 |
| Hybrid+Temporal vs TemporalOnly | +0.085 | [−0.009, +0.206] | 0.93 | no | 0.190 |
| BM25+Temporal vs Hybrid+Temporal | −0.034 | [−0.114, +0.013] | 0.20 | no | 0.120 |
| Hybrid vs BM25 | +0.032 | [−0.013, +0.095] | 0.85 | no | 0.097 |
| Dense vs Hybrid | −0.020 | [−0.168, +0.146] | 0.39 | no | 0.269 |

### MAP

| Contrast | Δ | 95% CI | P(A>B) | Excludes 0? |
|---|---|---|---|---|
| BM25 vs Dense | +0.013 | [−0.140, +0.148] | 0.58 | no |
| Temporal gain over Hybrid | −0.034 | [−0.103, +0.018] | 0.14 | no |
| Temporal gain over BM25 | +0.008 | [−0.079, +0.100] | 0.57 | no |
| Final vs BM25 | +0.031 | [−0.028, +0.108] | 0.78 | no |
| Hybrid+Temporal vs TemporalOnly | +0.058 | [−0.010, +0.142] | 0.93 | no |
| BM25+Temporal vs Hybrid+Temporal | −0.031 | [−0.106, +0.016] | 0.19 | no |
| Hybrid vs BM25 | +0.042 | [−0.016, +0.117] | 0.88 | no |
| Dense vs Hybrid | −0.055 | [−0.180, +0.088] | 0.22 | no |

### **No contrast on either metric has a CI that excludes zero.**

That is the primary result, and it cuts against both readings:

- It does **not** support "BM25 dominates Dense." BM25−Dense is −0.011 nDCG with
  a CI spanning ±0.17.
- It also does **not** support "Dense beats BM25." Same interval.
- The honest statement is **BM25 and Dense are not distinguishable at n=10.**

### Power statement

MDE (minimum detectable difference at 80% power, α=0.05, paired normal
approximation) is **0.291 nDCG for BM25 vs Dense** and 0.269 for Dense vs Hybrid.
With 10 queries, differences below roughly 0.1–0.2 nDCG are simply unmeasurable.
A non-significant result here is **not** evidence of no effect.

The one contrast that is comparatively well-powered is **Temporal gain over
Hybrid** (MDE 0.056, because temporal only alters 7 of 10 queries and the
per-query delta is low-variance). Its CI is [−0.063, +0.003] — it sits just
inside zero, with P(gain) = 0.04. So the pilot is *reasonably* powered for the
temporal effect and sees **no gain, with weak evidence of a small harm**. It does
not show a gain, but it is not the right instrument to rule one out either.

---"""

new_4_5 = """---

## 4. ~~Corrected Results — Graded Metrics, No Threshold~~ **INVALID — BUGGY POOL**

> **⚠️ INVALID**: The graded metrics in this section were computed on the v1 candidate pool, which had a **pool-construction bug** making it effectively BM25's top-20 rather than the union of BM25/Dense/Hybrid top-20s. This invalidates every Dense measurement (and by extension Hybrid, Hybrid+Temporal, Dense+Temporal, etc.). The "correction" in the original text only fixed a canonical-ID matching bug, NOT the union-pool bug.

> **Valid alternative**: See §6c (§6d) for metrics on the corrected v2 union pool (single-rater, no reliability estimate). Two-rater metrics await the double-annotation round.

~~nDCG@10 and MAP consume the raw 0/1/2 labels, so no arbitrary binarization is involved. Recall@10 and MRR are shown for continuity and still use the ≥1.0 threshold.

| Ranker | nDCG@10 | MAP | Recall@10 | MRR |
|---|---|---|---|---|
| BM25 | 0.479 | 0.320 | 0.368 | 0.800 |
| **Dense** | **0.490** | **0.307** | **0.348** | **0.900** |
| Hybrid | 0.511 | 0.362 | 0.396 | 0.850 |
| Hybrid+Temporal | 0.482 | 0.328 | 0.362 | 0.775 |
| Hybrid+Metadata | 0.511 | 0.362 | 0.396 | 0.850 |
| Final | 0.514 | 0.351 | 0.416 | 0.775 |
| BM25+Temporal | 0.448 | 0.297 | 0.351 | 0.725 |
| Dense+Temporal | 0.494 | 0.294 | 0.339 | 0.900 |
| TemporalOnly | 0.398 | 0.270 | 0.318 | 0.725 |
| MetadataOnly | 0.479 | 0.320 | 0.368 | 0.800 |~~

---

## 5. ~~Paired Bootstrap CIs on Every Contrast~~ **INVALID — BUGGY POOL**

> **⚠️ INVALID**: All bootstrap CIs in this section derive from the buggy-pool metrics in §4. They do not reflect valid uncertainty estimates for the corrected pool.

~~Paired design: each resample draws queries with replacement and computes both rankers' metric on the *same* resample, then takes the difference. n = 10 queries, 20,000 resamples, 95% CI. `P(A>B)` is reported because it degrades more gracefully than a p-value when the interval spans zero.

### nDCG@10

| Contrast | Δ | 95% CI | P(A>B) | Excludes 0? | MDE |
|---|---|---|---|---|---|
| BM25 vs Dense | −0.011 | [−0.187, +0.153] | 0.45 | no | 0.291 |
| Temporal gain over Hybrid | −0.028 | [−0.063, +0.003] | 0.04 | no | 0.056 |
| Temporal gain over BM25 | +0.003 | [−0.048, +0.076] | 0.51 | no | 0.108 |
| Final vs BM25 | +0.035 | [−0.012, +0.098] | 0.90 | no | 0.097 |
| Hybrid+Temporal vs TemporalOnly | +0.085 | [−0.009, +0.206] | 0.93 | no | 0.190 |
| BM25+Temporal vs Hybrid+Temporal | −0.034 | [−0.114, +0.013] | 0.20 | no | 0.120 |
| Hybrid vs BM25 | +0.032 | [−0.013, +0.095] | 0.85 | no | 0.097 |
| Dense vs Hybrid | −0.020 | [−0.168, +0.146] | 0.39 | no | 0.269 |

### MAP

| Contrast | Δ | 95% CI | P(A>B) | Excludes 0? |
|---|---|---|---|---|
| BM25 vs Dense | +0.013 | [−0.140, +0.148] | 0.58 | no |
| Temporal gain over Hybrid | −0.034 | [−0.103, +0.018] | 0.14 | no |
| Temporal gain over BM25 | +0.008 | [−0.079, +0.100] | 0.57 | no |
| Final vs BM25 | +0.031 | [−0.028, +0.108] | 0.78 | no |
| Hybrid+Temporal vs TemporalOnly | +0.058 | [−0.010, +0.142] | 0.93 | no |
| BM25+Temporal vs Hybrid+Temporal | −0.031 | [−0.106, +0.016] | 0.19 | no |
| Hybrid vs BM25 | +0.042 | [−0.016, +0.117] | 0.88 | no |
| Dense vs Hybrid | −0.055 | [−0.180, +0.088] | 0.22 | no |

### **No contrast on either metric has a CI that excludes zero.**

That is the primary result, and it cuts against both readings:

- It does **not** support "BM25 dominates Dense." BM25−Dense is −0.011 nDCG with a CI spanning ±0.17.
- It also does **not** support "Dense beats BM25." Same interval.
- The honest statement is **BM25 and Dense are not distinguishable at n=10.**

### Power statement

MDE (minimum detectable difference at 80% power, α=0.05, paired normal approximation) is **0.291 nDCG for BM25 vs Dense** and 0.269 for Dense vs Hybrid. With 10 queries, differences below roughly 0.1–0.2 nDCG are simply unmeasurable. A non-significant result here is **not** evidence of no effect.

The one contrast that is comparatively well-powered is **Temporal gain over Hybrid** (MDE 0.056, because temporal only alters 7 of 10 queries and the per-query delta is low-variance). Its CI is [−0.063, +0.003] — it sits just inside zero, with P(gain) = 0.04. So the pilot is *reasonably* powered for the temporal effect and sees **no gain, with weak evidence of a small harm**. It does not show a gain, but it is not the right instrument to rule one out either.~~

---"""

if old_4_5 in content:
    content = content.replace(old_4_5, new_4_5)
    with open('HUMAN_QRELS_VALIDATION.md', 'w', encoding='utf-8') as f:
        f.write(content)
    print("SUCCESS: Replaced sections 4 and 5")
else:
    print("FAILED: Old text not found")
    # Debug: find where it diverges
    idx = content.find("## 4. Corrected Results")
    if idx >= 0:
        print(f"Found section 4 at index {idx}")
        print(repr(content[idx:idx+200]))
    else:
        print("Section 4 not found at all")