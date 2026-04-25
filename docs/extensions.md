# Extension Workflows

[README.md](../README.md) and [QUICKSTART.md](../QUICKSTART.md) cover the main NIST path. This page covers the optional branches that reuse the same codebase.

Use these only if you want to go beyond the base NIST dataset and model workflow.

## What is in scope here

This repo keeps extension paths for:

- CMMC dataset variants
- HIPAA dataset variants
- embeddings generation
- Hugging Face upload helpers

If you want the published artifact list first, start with [artifact-map.md](artifact-map.md).

## Published datasets

The currently linked dataset outputs are:

- [ethanolivertroy/nist-cybersecurity-training](https://huggingface.co/datasets/ethanolivertroy/nist-cybersecurity-training)
- [ethanolivertroy/nist-publications-raw](https://huggingface.co/datasets/ethanolivertroy/nist-publications-raw)
- [ethanolivertroy/cmmc-training-core](https://huggingface.co/datasets/ethanolivertroy/cmmc-training-core)
- [ethanolivertroy/cmmc-training-balanced](https://huggingface.co/datasets/ethanolivertroy/cmmc-training-balanced)
- [ethanolivertroy/cmmc-training-comprehensive](https://huggingface.co/datasets/ethanolivertroy/cmmc-training-comprehensive)
- [ethanolivertroy/hipaa-compliance-training](https://huggingface.co/datasets/ethanolivertroy/hipaa-compliance-training)

The embeddings helper is in this repo, but this release does not point at a current public embeddings dataset.

## Optional setup

Start with the base environment, then install the extra dependencies only if you need one of these branches:

```bash
make setup
make setup-extensions
source .venv/bin/activate
```

If you plan to upload outputs from this machine:

```bash
hf auth login
hf auth whoami
```

## CMMC branch

The CMMC workflow starts from the extracted NIST corpus and builds three focused variants.

Relevant files:

- `scripts/create_cmmc_document_lists.py`
- `scripts/copy_cmmc_extracted_files.py`
- `src/prepare_cmmc_data.py`

Typical flow:

```bash
make download
make extract
make cmmc-lists
make cmmc-copy
make cmmc-core
make cmmc-balanced
make cmmc-comprehensive
```

Generated outputs:

- `data/cmmc/core_documents.json`
- `data/cmmc/balanced_documents.json`
- `data/cmmc/comprehensive_documents.json`
- `data/cmmc/<variant>/extracted/`
- `data/cmmc/<variant>/training/train.jsonl`
- `data/cmmc/<variant>/training/valid.jsonl`

To publish the generated variants:

```bash
python scripts/upload_cmmc_to_huggingface.py --username ethanolivertroy --variant all
```

## HIPAA branch

The HIPAA extension has two paths.

The smaller core path uses a public-domain HIPAA document set and runs through the same extraction and prep flow:

```bash
make hipaa-download-core
make hipaa-extract
make hipaa-prepare
```

Files used:

- `scripts/download_hipaa_docs.py`
- `src/extract_with_fallback.py`
- `src/prepare_hipaa_data.py`

The expanded v1.1 path splits CFR HTML, OCR guidance PDFs, and FDA guidance PDFs into separate sources:

```bash
make hipaa-download-cfr
make hipaa-download-ocr
make hipaa-download-fda
make hipaa-extract-v11
make hipaa-prepare
```

Files used:

- `scripts/download_cfr_html.py`
- `scripts/download_ocr_guidance.py`
- `scripts/download_fda_guidance.py`
- `scripts/extract_hipaa_v11_docs.py`
- `src/prepare_hipaa_data.py`

Outputs land under:

- `data/hipaa/raw/`
- `data/hipaa/extracted/`
- `data/hipaa/training/`

Published dataset:

- [ethanolivertroy/hipaa-compliance-training](https://huggingface.co/datasets/ethanolivertroy/hipaa-compliance-training)

## Embeddings branch

The embeddings helper uses OpenAI's `text-embedding-3-small` model and writes Parquet plus optional FAISS outputs from any training directory with `train.jsonl` and `valid.jsonl`.

```bash
OPENAI_API_KEY=your-key make embeddings
```

By default it reads from `data/training/` and writes to `data/embeddings/`.

Key file:

- `scripts/generate_embeddings.py`

If FAISS is not installed, the script still writes Parquet outputs. Add a compatible `faiss-cpu` package yourself if you want local index creation.

## Upload helpers

The repo keeps the upload helpers used to publish the main outputs:

- `scripts/upload_to_huggingface.py` for the main training dataset
- `scripts/upload_raw_pdfs.py` for the raw NIST PDF corpus
- `scripts/upload_cmmc_to_huggingface.py` for the CMMC variants

Example commands:

```bash
python scripts/upload_to_huggingface.py --dataset-dir data/training --name nist-cybersecurity-training --username ethanolivertroy
python scripts/upload_raw_pdfs.py --username ethanolivertroy
python scripts/upload_cmmc_to_huggingface.py --username ethanolivertroy --variant all
```
