# Model Evaluation

This page records the current local eval baseline for the Ollama-published `HackIDLE-NIST-Coder` line.

## Scope

This note is about the Ollama-published model:

- `etgohome/hackidle-nist-coder:latest`

On April 22, 2026, that tag matched the `v1.1` line in the local Ollama install used for this check.

This is not a benchmark. It is a small grounding check aimed at the kinds of mistakes that matter for NIST-heavy work.

## Eval setup

The repo includes a small repeatable harness:

```bash
make eval
```

Under the hood:

```bash
python scripts/eval_ollama.py --model hackidle-nist-coder
```

Key files:

- cases: [`eval/ollama_smoke_cases.json`](../eval/ollama_smoke_cases.json)
- result snapshot: [`eval/results/2026-04-22-etgohome-hackidle-nist-coder-latest.json`](../eval/results/2026-04-22-etgohome-hackidle-nist-coder-latest.json)

## Result summary

The April 22, 2026 smoke eval against `etgohome/hackidle-nist-coder:latest` failed 4 of 5 cases.

What it handled reasonably well:

- it stayed in-domain
- it produced plausible NIST-flavored language
- it handled the FIPS 140-2 vs. 140-3 comparison at a rough high level

## Where it failed

The current model still missed exact grounding on:

- named reference-architecture components in SP 800-207
- the full seven-step SP 800-37 Rev. 2 RMF sequence
- the exact CM-6 control name and description
- stronger document selection plus logging and audit grounding for a contractor remote-access planning prompt

## What that means

The problem is not random output. The problem is that the model sounds close enough to trust while still missing exact structure, exact names, or exact step order.

That matters in the kinds of work people are likely to use it for:

- control interpretation
- architecture discussions
- compliance drafting
- policy crosswalk work

"Almost right" is expensive in those settings.

## Current trust boundary

Based on this eval, the model looks usable for:

- brainstorming where to start in NIST
- surfacing likely document families
- rough planning questions
- draft explanations that a human will verify against source documents

Based on this eval, it does not look strong enough for:

- exact control names
- exact framework step sequences
- exact reference-architecture component naming
- answers that need source-level correctness on the first pass

## What to improve next

If this model line gets another round of work, these are the highest-value fixes:

1. Add targeted training examples for exact control names, exact RMF step ordering, and exact SP 800-207 architecture components.
2. Expand the eval set before retraining so every failure mode becomes a stable regression check.
3. Add a citation-oriented or retrieval-assisted path for fact-heavy answers instead of relying on the fine-tuned weights alone.
4. Split "practical planning" cases from "exact wording and citation" cases so progress is easier to measure.
5. Keep dated eval snapshots in the repo so public claims stay tied to actual runs.
