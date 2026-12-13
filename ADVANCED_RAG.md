# Orbit | Advanced RAG evaluation

## Kick-off · 13 December 2026

**Decision to make.** Can Orbit send substantially more relevant evidence to Qwen
without losing the policies needed to answer a visitor's question?

### Why this matters

In [Module 3](docs/VALIDATION.md), all 16 answerable development queries found at
least one expected chunk. Yet answers sometimes mixed unrelated policies. For
example, the source for guest access sits next to general plan terms and the model
can cite the wrong one. A visitor checking a refund or a guest restriction should
be able to verify the answer without reading several unrelated policies. Hit rate
alone has no room to demonstrate that improvement here.

### Endpoints and success criteria

Each answerable query has a set **G** of sections that directly supply the
requested facts. **S** is the unique set actually passed to the generator, after
filtering. Documents sharing only the topic or product name get no credit.

1. **Primary — macro context precision.** Average `|S ∩ G| / |S|` over answerable
   questions. An empty selection scores zero. This measures evidence quality per
   user request even when the number of selected chunks varies.
2. **Guardrail — macro evidence recall.** Average `|S ∩ G| / |G|`. Dropping all
   but the strongest match could hide a second required policy. Allow at most
   a two percentage point loss relative to the original system at default settings.
   Also inspect the fraction of compound questions with every required source.

Target a **30% relative increase** in the primary metric over the original at
the default settings. Use `100 × (after / before − 1)`, and show the absolute
percentage point change separately. Require the lower endpoint of a paired 95%
bootstrap interval to exceed +30% for a strong claim. Check the complete-evidence
rate on compound requests for regressions. Report empty-context rate on unsupported
requests separately. A retrieved related passage does not imply a wrong answer.
Inspect source counts, retrieval latency and actual generated answers as diagnostics.

### Frozen data and operating conditions

- **Baseline** is commit `e686eb9`. It embeds the whole question with
  EmbeddingGemma 300M, uses persistent Qdrant cosine search with k = 4 and
  keeps every score at least 0.40. Keep documents, embedding weights, generation
  prompt, Qwen 3.5 4B, and decoding settings fixed across arms.
- **Development** combines the [20 existing cases](data/evaluation.jsonl) with
  [eight compound requests](data/advanced/development.jsonl). The four original
  guest regressions remain a separate safety check because one repeats Q09.
- **Confirmation** uses [50 new questions](data/advanced/holdout.jsonl). Thirty
  single-section cases cover all 30 sections once, 12 require two sources and
  eight have no answer. Fix the split and labels before implementation. Select
  the method on development results and lock it before scoring the holdout.
  The author knows the handbook and wrote these synthetic questions. This is
  a query-level holdout in the same domain with overlapping topics.
- **Variability** is assessed with three real retrieval passes per arm at the
  default settings. Average each query over passes before resampling. Draw 10,000
  paired samples with replacement within single and compound strata, seed 42.
  Repeated runs measure retrieval stability and add no independent sample size.
  Intervals describe this query mix and do not capture all annotation uncertainty.
- **Sensitivity** checks cover a smaller candidate budget (k = 2), a larger
  one (k = 6) and a stricter floor (0.50 at k = 4). Run each once per arm.
  Keep the original defaults as the primary comparison, even if another setting
  scores better. Hold the maximum number of context chunks equal within each pair.

### Planned interventions

Measure the original policy first. Compare a single-result cutoff as an ablation
on the development set. Then test a relative score cutoff that keeps close
alternatives while dropping weak matches. For multi-part questions, evaluate
separate searches for each independently worded clause and combine their best
evidence within the same context budget. No answer labels or question IDs are
available to the live retrieval logic. Prefer a simple local policy with no
additional model dependency.

Keep a dated record of baseline, attempts, failures, final measurements and
limitations below. Preserve raw measurements and a reproducible command in Git.

## Milestone 1 · Baseline and two rejected cutoffs

The [original measurements](reports/advanced/baseline.md) used the unchanged
retrieval implementation from Module 3. At default settings, 24 answerable
development requests received 78 chunks. A typical user saw 3.25 passages.
The primary score averaged **49.31%** and recall reached **97.92%**. All three
passes produced identical ordered source IDs. The stricter absolute floor of
0.50 raised precision to 61.81% but reduced recall to 87.50%.

Two offline ablations replayed the saved ordered results at the default floor.
They use the same cases and do not involve new model calls. Reproduce them with
`uv run python scripts/context_ablation.py`.

| Development policy | Macro precision | Macro recall | Complete compound evidence |
|---|---:|---:|---:|
| Original | 49.31% | 97.92% | 8/9 |
| First result only | 91.67% | 75.00% | 0/9 |
| Within 0.06 cosine of the leader | 93.06% | 93.75% | 6/9 |

**Decision.** Reject both cutoffs as standalone changes. A caller asking about
a room and a cancellation needs both policies. With one answer slot this is
impossible. A relative cutoff retains close alternatives such as the 90-minute
Luna price in Q04 and the guest policy in the existing Sputnik regression.
The margin of 0.06 allows the observed 0.047 gap in that regression with some
headroom. Yet in D07 the cancellation rule trails late arrival by 0.103.
In D08 the cash policy misses the absolute floor entirely. Improve coverage by
searching independently worded clauses as well as the whole request.

## Milestone 2 · Focused retrieval selected on development

The [focused selector](src/orbit_rag/selection.py) keeps the whole question and
splits up to three independently worded English clauses at question boundaries
or a conjunction followed by a question word. It embeds those strings in one
local batch. Each vector searches the same collection for up to k candidates.

Each clause reserves its best match if it meets the absolute floor. The full
question contributes matches within 0.06 of its leader that also meet the floor.
Deduplicate by chunk ID, prioritize clause winners in input order if space runs
out, and cap the final context at k. Sort it by each chunk's best cosine across
searches. The generator receives the original question and the selected passages.
No extra LLM, remote service, or new index is required.

[Paired results on development](reports/advanced/development.md) show precision
rising from **49.31% to 90.28%** (+83.10% relative, paired 95% interval +50.88%
to +125.21%). Recall rose from 97.92% to 100%. All nine compound questions
received complete evidence. The price of greater coverage is more vector queries
for compound inputs. Median retrieval time was 141.5 ms originally and 171 ms
with focused selection. The unsupported empty-context rate stayed at 2/4.

**Lock decision before confirmation.** Select focused retrieval with the 0.06
margin, k = 4, and floor 0.40. Keep the original implementation as a control.
Do not tune on the confirmation set. Even though k = 2 did well in development,
the original budget allows more room for close ties. The small development set
already exposes a limitation. Splitting Q03's generic question about hourly price
introduces an unrelated single-visit tariff. Always inspect the evidence shown.
