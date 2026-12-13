# Orbit | Advanced RAG evaluation

## Result at a glance

Orbit now searches the full request and its individual questions, then removes
weak matches. The same local models and 30 handbook sections serve both policies.
These scores measure the **sources sent to the language model**. Generated
answers have a separate, smaller set of checks.

| Default setting, k = 4, cosine ≥ 0.40 | Original precision | Focused precision | Relative gain (paired 95% interval) | Recall, original → focused |
|---|---:|---:|---:|---:|
| [Development, 28 requests](reports/advanced/development.md) | 49.31% | 90.28% | +83.10% (+50.88 to +125.21%) | 97.92% → 100.00% |
| [Initial holdout, 50](reports/advanced/holdout.md) | 60.52% | 88.29% | +45.90% (+26.95 to +70.00%) | 98.81% → 100.00% |
| [Additional replication, 100](reports/advanced/replication.md) | 51.49% | 86.51% | +68.02% (+49.39 to +90.34%) | 95.24% → 93.45% |

Both unseen query sets exceeded the 30% target by point estimate. Only the
additional replication cleared the target at the lower end of the interval.
Focused retrieval is now the default. **Original** remains available in
Streamlit for comparisons and questions where a secondary policy may be missing.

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

## Milestone 3 · Confirmation on 50 frozen requests

The selector was locked at `927f496`. The [confirmation report](reports/advanced/holdout.md)
contains all questions and both selections. At k = 4 and 0.40, macro precision
rose from **60.52% to 88.29%** (+27.78 percentage points, **+45.90% relative**).
Recall rose from 98.81% to 100%. Compound coverage rose from 11/12 to 12/12.
All three passes returned identical ordered IDs for both methods. Only 3/8
unanswerable cases had empty context in either arm.

**Interpretation.** The primary point estimate exceeds the assignment target
and the paired 95% interval of **+26.95% to +70.00%** excludes zero. Its lower
endpoint falls short of the stricter +30% criterion defined at kick-off. Stable
repeats cannot address uncertainty from the small number of distinct requests.

| k | Floor | Original precision | Focused precision | Relative change | Focused recall |
|---:|---:|---:|---:|---:|---:|
| 4 | 0.40 | 60.52% | 88.29% | +45.90% | 100.00% |
| 2 | 0.40 | 76.19% | 91.67% | +20.3% | 100.00% |
| 6 | 0.40 | 57.78% | 88.17% | +52.6% | 100.00% |
| 4 | 0.50 | 71.03% | 84.92% | +19.6% | 86.90% |

A tighter budget already removes distractors from the original method. A high
floor removes useful evidence from both methods. No universal 30% gain across
operating conditions is claimed. At the original defaults, mean context size
fell from 2.64 to 1.60 chunks. Median retrieval time rose from 148.5 to 166 ms.
S15 illustrates a regression. Searching the second clause about business days
on its own adds an unrelated organization policy to a refund question.

### One further replication planned after observing the interval

Make one additional measurement with the same locked selector and defaults.
Freeze [100 additional requests](data/advanced/replication.jsonl) before scoring
them. Keep the 60:24:16 mix of single, compound and unsupported requests.
Test two more questions per section and 24 two-section questions. Use three
passes at the primary setting and the same paired interval. Report this
post-hoc replication separately, retain the original result regardless of the
outcome and stop after this batch. Shared sections and authorship limit the
independence of these questions. No tuning, filtering or replacement of cases
is permitted after seeing their scores.

## Milestone 4 · Replication and decision

Commit `9c06cf9` froze the additional questions. The [full results](reports/advanced/replication.md)
and [per-pass records](reports/advanced/replication.json) cover 100 requests,
including 84 answerable ones. Mean precision gained **35.02 percentage points**
or **68.02% relative**. Of 84 answerable requests, 52 improved, 30 tied and two
got worse. Mean context size fell from 2.93 to 1.51 sections. Median retrieval
time rose from 151 to 154 ms. Timing includes local model and index checks and
varies with the machine and model warm-up.

The paired 95% interval was **+49.39% to +90.34%**. The ordered source IDs
were identical across all three passes of each policy. As a sensitivity check,
resampling questions with identical required source sets together within each
stratum gave **+47.32% to +94.14%**. This accounts for some repeated subject
matter. These estimates are conditional on the synthetic question mix and the
chosen labels. The second experiment was planned after the first result.
The two studies are reported separately and share a handbook and an author.

**Cost of filtering.** Recall lost **1.79 percentage points**, within the
two-point budget by point estimate. Complete two-source answers became less
likely at retrieval time, moving from 20/24 to 19/24. Both methods returned
empty context for 11/16 unsupported questions. Neither the recall tolerance
nor the frequency of correct refusals is guaranteed on future traffic.

| Cases | What changed |
|---|---|
| r061, r065, r070 | Focused retrieval dropped closing time, the room refund bracket or the unpaid hold time while keeping the other rule. One correct passage can still score perfect precision. |
| r080, r084 | Independent searches recovered the cash policy and Saturday admission respectively, completing two answers. |
| r018 | The selected passage covers availability and payment for extensions. It lacks the requested 30-minute increment. Only the duration rule was labeled essential, which illustrates the limits of exact ID scoring. |
| r046, r050 | Both policies missed the event balance deadline and the receipt delivery method. Filtering cannot recover candidates absent from every search. |

**Decision.** Keep the focused policy for this demonstration. It improves the
relevance of displayed citations while meeting the measured recall budget.
Stop after the planned replication. A future experiment should collect questions
from independent users, ask a second reviewer to label essential and optional
evidence, and test whether keeping a second passage when clauses select the
same winner recovers missing facts. Evaluate full answers for completeness too.

### What changed in real answers

In the local comparison for d08, both methods found the price of black-and-white
A4 printing, 10 rubles per side. The original answer reported insufficient
payment information. The focused answer also cited the payment rule, which
allows cards and QR payments and excludes cash. In m08, focused retrieval found
both the replacement pass policy and instructions for obtaining the Wi-Fi
password. The original search only found the pass policy.

With focused retrieval, Qwen matched the required answer patterns in
[16/16 answerable cases and declined 4/4 unsupported requests](reports/advanced/answers.json).
It passed [four guest-policy checks](reports/advanced/guests.json), including
the cafe restriction. Manual inspection still found omissions. In q09 the
answer mentioned the cafe, time limit and registration but omitted the
once-per-day condition. In q08 it volunteered cancellation details. In q10
it assumed a booth location. The precision improvement cannot be interpreted
as an equivalent change in answer accuracy.

## Reproduce the measurements

From the repository root, install the locked environment and check the saved
measurements offline. The audit verifies labels, corpus and case hashes, context
budgets, metrics, intervals and Markdown summaries against the raw observations.

```powershell
uv sync --locked
uv run pytest -q
uv run python scripts/verify_benchmark.py
uv run python scripts/context_ablation.py
```

For a new live run, start Ollama and use the [default configuration](README.md#configuration).
Use the same model digests as the saved runs for an exact comparison. Download
the models once if they are absent. Run the commands sequentially because
Qdrant Local uses an exclusive directory lock. The benchmark fixes the search
settings per comparison. It writes fresh Markdown and JSON files under `.local`
and preserves the published observations.

```powershell
ollama pull embeddinggemma:300m
ollama pull qwen3.5:4b
uv run orbit doctor
uv run orbit ingest
uv run python -m orbit_rag.benchmark --split development --policies baseline --output .local/baseline
uv run python -m orbit_rag.benchmark --split development --output .local/development
uv run python -m orbit_rag.benchmark --split holdout --output .local/holdout
uv run python -m orbit_rag.benchmark --split replication --output .local/replication
```

Compare two answers with a single command, repeat the generation checks, or
open the UI. The CLI runs each policy on the same original question.

```powershell
$env:ORBIT_RETRIEVAL_MODE = "focused"
uv run orbit compare "How much is black-and-white printing? Can I pay with cash?"
uv run orbit compare "How do I replace a lost QR pass, and where can I get the Wi-Fi password?"
uv run orbit evaluate --with-answers --output .local/answers.json
uv run orbit evaluate --with-answers --questions data/guest_regressions.jsonl --output .local/guests.json
uv run streamlit run app.py
```
