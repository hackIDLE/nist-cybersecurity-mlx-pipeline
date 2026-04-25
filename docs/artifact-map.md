# Artifact Map

Use this page to find the public artifacts that came out of this codebase and to see which repo owns what.

## Code

Canonical public repo:

- [hackIDLE/nist-cybersecurity-mlx-pipeline](https://github.com/hackIDLE/nist-cybersecurity-mlx-pipeline)

Personal mirror:

- [ethanolivertroy/nist-cybersecurity-mlx-pipeline](https://github.com/ethanolivertroy/nist-cybersecurity-mlx-pipeline)

The hackIDLE repo is the main home. The personal repo is just a mirror.

## Datasets

The main dataset and its follow-on branches live on Hugging Face:

- main training dataset: [ethanolivertroy/nist-cybersecurity-training](https://huggingface.co/datasets/ethanolivertroy/nist-cybersecurity-training)
- raw source PDFs: [ethanolivertroy/nist-publications-raw](https://huggingface.co/datasets/ethanolivertroy/nist-publications-raw)
- CMMC core variant: [ethanolivertroy/cmmc-training-core](https://huggingface.co/datasets/ethanolivertroy/cmmc-training-core)
- CMMC balanced variant: [ethanolivertroy/cmmc-training-balanced](https://huggingface.co/datasets/ethanolivertroy/cmmc-training-balanced)
- CMMC comprehensive variant: [ethanolivertroy/cmmc-training-comprehensive](https://huggingface.co/datasets/ethanolivertroy/cmmc-training-comprehensive)
- HIPAA follow-on dataset: [ethanolivertroy/hipaa-compliance-training](https://huggingface.co/datasets/ethanolivertroy/hipaa-compliance-training)

This repo covers the base NIST pipeline directly and keeps the CMMC, HIPAA, raw-publication, and embeddings paths as optional extensions.

## Models

These public model artifacts came out of the same training and packaging workflow:

- Ollama model page: [etgohome/hackidle-nist-coder](https://ollama.com/etgohome/hackidle-nist-coder)
- MLX 4-bit model: [ethanolivertroy/HackIDLE-NIST-Coder-MLX-4bit](https://huggingface.co/ethanolivertroy/HackIDLE-NIST-Coder-MLX-4bit)
- GGUF model: [ethanolivertroy/HackIDLE-NIST-Coder-GGUF](https://huggingface.co/ethanolivertroy/HackIDLE-NIST-Coder-GGUF)
- v1.1 MLX 4-bit model: [ethanolivertroy/HackIDLE-NIST-Coder-v1.1-MLX-4bit](https://huggingface.co/ethanolivertroy/HackIDLE-NIST-Coder-v1.1-MLX-4bit)
- v1.1 GGUF model: [ethanolivertroy/HackIDLE-NIST-Coder-v1.1-GGUF](https://huggingface.co/ethanolivertroy/HackIDLE-NIST-Coder-v1.1-GGUF)

The weights are not checked into this repo. This repo keeps the code that produced them.

Current limitations and eval notes for the Ollama-published line are in [model-evaluation.md](model-evaluation.md).

## Start Here

If the goal is to rerun the main NIST workflow:

1. start with [README.md](../README.md)
2. follow [QUICKSTART.md](../QUICKSTART.md)
3. use [extensions.md](extensions.md) only if you want the CMMC, HIPAA, embeddings, or upload branches
4. read [project-history.md](project-history.md) if you want the dated project timeline

If the goal is to understand what was published from this project, start on this page and then follow the matching dataset or model link.
