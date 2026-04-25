# Ollama Copy

This file tracks the public-facing copy for the Ollama page for `etgohome/hackidle-nist-coder`.

The exact public README body is in [README.public.md](README.public.md).

## Short description

NIST-focused local model trained on a 596-publication corpus. Useful for brainstorming, draft explanations, and finding likely NIST docs to read next. Not reliable enough yet for exact control names, RMF step lists, or SP 800-207 component names without source checking.

## Longer page copy

HackIDLE-NIST-Coder v1.1.1 is a prompt and metadata patch over the v1.1 model built from Qwen2.5-Coder-7B-Instruct and trained on `530,912` examples from `596` NIST publications.

Use it for NIST-grounded brainstorming, draft explanations, and document discovery. Do not use it as the source of truth for exact control names, RMF step ordering, SP 800-207 reference-architecture components, or compliance language that will be reused without checking the original publication.

I ran a small local smoke eval on April 22, 2026 against `etgohome/hackidle-nist-coder:latest`. In that local Ollama install, `latest` matched the v1.1 line. It passed `1/5` cases. It stayed in-domain and handled a rough FIPS 140-2 vs. FIPS 140-3 comparison, but it missed exact grounding on SP 800-207 components, SP 800-37 Rev. 2 RMF ordering, CM-6 wording, and one contractor remote-access planning prompt.

Dataset:

- https://huggingface.co/datasets/ethanolivertroy/nist-cybersecurity-training

Model artifacts:

- https://huggingface.co/ethanolivertroy/HackIDLE-NIST-Coder-v1.1-MLX-4bit
- https://huggingface.co/ethanolivertroy/HackIDLE-NIST-Coder-v1.1-GGUF

## Modelfile update

The checked-in `Modelfile.v1.1.1` changes the public system prompt to set the same expectations inside the model itself.

It does not retrain or change the weights. It wraps the existing v1.1 Ollama model with a more honest system prompt.

`v1.1` should stay pinned to the original v1.1 model. `v1.1.1` and `latest` should point to the prompt and metadata patch.
