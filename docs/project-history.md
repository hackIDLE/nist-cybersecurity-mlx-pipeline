# Project History

This page records when the project started, how it expanded, and what this release repo preserves from the original working directory.

## Anchored start date

The start date is easy to pin down from the local machine:

- the `nist-tuned-model` folder was created on October 12, 2025 at 3:38:59 PM EDT
- the earliest source files still on disk landed between `4:19 PM` and `4:32 PM` that same afternoon
- the first Claude history entry tied to the original `nist-tuned-model` workspace was on October 12, 2025 at 3:57:00 PM EDT

That first prompt was the core ask: fine-tune a local model on NIST 800-series, FIPS, IR, and related cybersecurity material pulled from NIST CSRC.

The preserved Claude history for this project path currently has `226` prompts. This was not a one-shot build. It was an extended working session that turned into a dataset, a model line, and several follow-on datasets.

Claude assisted as an agent during the build and later during the release cleanup. That is part of the project history, but the repo is meant to stand on its own for anyone who clones it and follows the steps.

## Timeline

These are the main milestones I can anchor from local Claude history and local file timestamps:

1. October 12, 2025: the NIST fine-tuning project starts. The same afternoon I chose Docling for extraction and added MarkItDown as a fallback for ugly PDFs.
2. October 13, 2025: the first Hugging Face dataset publication push happens. This is also when I noted that the dataset looked like one of the largest NIST cybersecurity datasets of this type on Hugging Face.
3. October 14, 2025: GGUF conversion, Ollama packaging, and public model sharing become the main focus.
4. October 20 to October 22, 2025: embeddings, broken-link cleanup, CSWP expansion, raw-publication upload, and v1.1 model notes show up in the project history.
5. October 28, 2025: the workflow branches into CMMC and then HIPAA follow-on datasets instead of staying NIST-only.

## How the scope expanded

The original shape was straightforward:

1. download the public NIST corpus
2. extract it cleanly enough to train on
3. build chat-style training data
4. fine-tune locally on Apple Silicon
5. package the result for local use and public sharing

The working directory later picked up:

- v1.1 data refresh work
- CSWP additions
- embeddings
- raw-publication uploads
- CMMC variants
- HIPAA variants
- Ollama, GGUF, and Hugging Face packaging helpers

That was productive while the project was still evolving. It is not the right public entry point. This release repo narrows the scope back down to the part someone else can rerun.

## Historical data notes

These observations come from the original working directory:

- `data/raw/` contained `596` PDFs
- `data/extracted/` contained `596` JSON files and `596` Markdown files
- `data/training_v1.1_complete/data_stats.json` reported `530,912` examples

One important older bug:

- the historical stats pass counted both JSON and Markdown files when both existed
- that inflated `source_documents` counts in generated stats
- this repo fixes that by deduplicating per document stem and preferring JSON when both outputs exist

## What this release repo keeps

The shortest path through the public repo is still:

1. `src/download_all_nist.py`
2. `src/extract_with_fallback.py`
3. `src/prepare_data_chunked.py`
4. `src/train.py`
5. `scripts/deploy_to_ollama.sh`

For the full published artifact list, see [artifact-map.md](artifact-map.md).

## Things That Can Wait

These are still future work:

- extra release automation and tagging cleanup
- broader evaluation sets and benchmark prompts
- tighter model-card copy for every public model variant
