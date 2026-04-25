#!/usr/bin/env python3
"""
Upload NIST Cybersecurity Training Dataset to Hugging Face

This script uploads the prepared training dataset to Hugging Face Hub
with proper metadata, README, and dataset card.
"""

import argparse
import json
from pathlib import Path
from huggingface_hub import HfApi, create_repo, upload_file
from typing import Optional


def create_dataset_card(stats: dict, output_path: Path, dataset_dir: Path, repo_id: str):
    """Create a comprehensive dataset card (README.md) for Hugging Face."""

    train_path = dataset_dir / "train.jsonl"
    valid_path = dataset_dir / "valid.jsonl"
    train_size_mb = f"{train_path.stat().st_size / 1024 / 1024:.0f}MB" if train_path.exists() else "unknown"
    valid_size_mb = f"{valid_path.stat().st_size / 1024 / 1024:.0f}MB" if valid_path.exists() else "unknown"

    card_content = f"""---
language:
- en
license: cc0-1.0
size_categories:
- 100K<n<1M
task_categories:
- question-answering
- text-generation
pretty_name: NIST Cybersecurity Standards Training Dataset
tags:
- cybersecurity
- nist
- security-controls
- compliance
- standards
- government
---

# NIST Cybersecurity Standards Training Dataset

## Dataset Summary

This dataset contains **{stats['total_examples']:,} training examples** built from **{stats['source_documents']} source documents**, including:

- FIPS (Federal Information Processing Standards)
- SP 800 series (Special Publications)
- IR (Interagency/Internal Reports)
- CSWP (Cybersecurity White Papers)

The dataset is designed for fine-tuning large language models to become experts in NIST cybersecurity standards, controls, frameworks, and best practices.

## Dataset Statistics

- **Total Examples**: {stats['total_examples']:,}
- **Training Examples**: {stats['train_examples']:,}
- **Validation Examples**: {stats['validation_examples']:,}
- **Train/Valid Split**: {stats['train_split']:.0%} / {1-stats['train_split']:.0%}
- **Source Documents**: {stats['source_documents']}
- **Max Chunk Size**: {stats['max_chunk_size']} characters
- **Chunking Method**: Sentence-aware with {200} character overlap

## Data Format

Each example follows the chat format with system/user/assistant messages:

```json
{{
  "messages": [
    {{
      "role": "system",
      "content": "You are a NIST-focused cybersecurity assistant trained on public NIST publications..."
    }},
    {{
      "role": "user",
      "content": "What is Zero Trust Architecture?"
    }},
    {{
      "role": "assistant",
      "content": "According to NIST SP 800-207..."
    }}
  ],
  "metadata": {{
    "source": "NIST SP 800-207",
    "type": "section",
    "chunk_id": 0
  }}
}}
```

## Data Collection

### Source Documents

All documents were downloaded from the [NIST Computer Security Resource Center (CSRC)](https://csrc.nist.gov/publications/search):

- **Source inventory**: recorded in the repo download metadata and `data_stats.json`
- **Extraction results**: generated from the same local pipeline used in this repo
- **Extraction Methods**:
  - Primary: [Docling](https://github.com/DS4SD/docling) (IBM's document understanding library)
  - Fallback: [MarkItDown](https://github.com/microsoft/markitdown) (Microsoft's conversion utility)

### Data Preparation

The training data was generated using a **smart chunking strategy** with 5 extraction methods:

1. **Section-based**: Extracts questions from document sections and headings
2. **Control-based**: Generates Q&A for security control definitions (e.g., AC-1, SC-7)
3. **Definition-based**: Creates examples from glossary terms and definitions
4. **Table-based**: Extracts structured data from tables
5. **Semantic chunks**: Sentence-aware chunking with context preservation

**Key Features**:
- Sentence-boundary aware (no mid-sentence cuts)
- 2000 character chunks with 200 character overlap
- Preserves document context and metadata
- Tracks chunk provenance and source documents

## Intended Use

### Primary Use Cases

1. **Fine-tuning LLMs** for NIST-aware cybersecurity workflows
2. **Training compliance chatbots** for NIST standards
3. **Question-answering systems** for security professionals
4. **Retrieval-augmented generation (RAG)** knowledge base
5. **Educational tools** for learning NIST frameworks

### Out-of-Scope Uses

- This dataset should NOT be used for malicious purposes
- Not suitable for generating exploits or attack tools
- Should be used for defensive security education only

## Dataset Structure

### Files

- `train.jsonl`: {stats['train_examples']:,} training examples ({train_size_mb})
- `valid.jsonl`: {stats['validation_examples']:,} validation examples ({valid_size_mb})

### Field Descriptions

- `messages`: List of chat messages (system, user, assistant)
- `metadata.source`: Source document title
- `metadata.type`: Extraction type (section, control, definition, table, chunk)
- `metadata.chunk_id`: Chunk number within source document

## Coverage

This dataset covers major NIST cybersecurity topics including:

- Access Control (AC)
- Audit and Accountability (AU)
- Security Assessment (CA)
- Configuration Management (CM)
- Contingency Planning (CP)
- Identification and Authentication (IA)
- Incident Response (IR)
- Risk Assessment (RA)
- System and Communications Protection (SC)
- System and Information Integrity (SI)
- Cloud Security
- Zero Trust Architecture
- Privacy Controls
- Supply Chain Risk Management
- Cryptographic Standards (FIPS 140, FIPS 197, FIPS 200)
- And much more...

## Limitations

1. **US Government Focus**: Dataset reflects US federal cybersecurity requirements
2. **Static Snapshot**: Captured NIST publications as of October 2025
3. **Extraction Artifacts**: Some PDF conversion artifacts may remain
4. **Chunking Boundaries**: Long documents are split; context may be limited per chunk

## Ethical Considerations

- All source documents are **public domain** (US Government works)
- Dataset is intended for **defensive cybersecurity** education only
- Users should verify critical information against original NIST publications
- Not a substitute for official NIST guidance or professional security advice

## Citation

If you use this dataset, please cite:

```bibtex
@dataset{{nist_cybersecurity_training_2025,
  title={{NIST Cybersecurity Standards Training Dataset}},
  author={{Troy, Ethan}},
  year={{2025}},
  publisher={{Hugging Face}},
  url={{https://huggingface.co/datasets/{repo_id}}}
}}
```

## License

**CC0 1.0 Universal (Public Domain)**

All NIST publications are works of the US Government and are in the public domain. This dataset maintains that public domain status.

## Dataset Creation

### Source Data

- **NIST CSRC**: https://csrc.nist.gov/publications/search
- **Document Types**: FIPS, SP, IR, CSWP (Final publications only)
- **Extraction Date**: October 2025
- **Document Count**: {stats['source_documents']} source documents in this dataset snapshot

### Tools Used

- **Docling** (v2.x): Primary PDF extraction with structure preservation
- **MarkItDown** (v0.x): Fallback PDF-to-Markdown conversion
- **pdfminer.six**: Direct text extraction for edge cases
- **Custom scripts**: Smart chunking and Q&A generation

### Quality Assurance

- JSON-first deduplication so the same document is not counted twice when both JSON and Markdown extractions exist
- Automated section, control, definition, table, and chunk extraction
- Sentence-boundary aware chunking
- Metadata tracking for provenance

## Contact

For questions, issues, or contributions, please open an issue on the [project repository](https://github.com/hackIDLE/nist-cybersecurity-mlx-pipeline).

## Acknowledgments

- **NIST** for making cybersecurity standards freely available
- **IBM Research** for the Docling document understanding library
- **Microsoft** for MarkItDown conversion utilities
- The open-source ML community

---

**Built with**: Docling, MarkItDown, MLX, and open-source tools
"""

    output_path.write_text(card_content, encoding='utf-8')
    print(f"✓ Dataset card created: {output_path}")


def upload_dataset(
    dataset_name: str,
    dataset_dir: Path,
    hf_username: Optional[str] = None,
    private: bool = False,
    auto_confirm: bool = False
):
    """
    Upload dataset to Hugging Face Hub.

    Args:
        dataset_name: Name for the dataset (e.g., 'nist-cybersecurity-training')
        dataset_dir: Directory containing train.jsonl and valid.jsonl
        hf_username: Hugging Face username (if None, will prompt)
        private: Whether to create a private dataset
        auto_confirm: Skip confirmation prompt
    """

    # Load dataset statistics
    stats_path = dataset_dir / 'data_stats.json'
    with open(stats_path) as f:
        stats = json.load(f)

    # Get username if not provided
    if hf_username is None:
        print("\n" + "="*60)
        print("Hugging Face Upload")
        print("="*60)
        hf_username = input("Enter your Hugging Face username: ").strip()
        auto_confirm = False  # Always prompt if username was not provided

    # Create repository name
    repo_id = f"{hf_username}/{dataset_name}"

    # Create dataset card
    readme_path = dataset_dir / 'README.md'
    create_dataset_card(stats, readme_path, dataset_dir, repo_id)

    # Initialize Hugging Face API
    api = HfApi()

    print(f"\nCreating dataset repository: {repo_id}")
    print(f"Private: {private}")
    print(f"Statistics:")
    print(f"  - Total examples: {stats['total_examples']:,}")
    print(f"  - Training examples: {stats['train_examples']:,}")
    print(f"  - Validation examples: {stats['validation_examples']:,}")
    print(f"  - Source documents: {stats['source_documents']}")

    # Confirm upload
    if not auto_confirm:
        confirm = input("\nProceed with upload? [y/N]: ").strip().lower()
        if confirm != 'y':
            print("Upload cancelled.")
            return
    else:
        print("\nAuto-confirming upload (username provided via CLI)...")

    try:
        # Create repository
        print("\nCreating repository...")
        create_repo(
            repo_id=repo_id,
            repo_type="dataset",
            private=private,
            exist_ok=True
        )
        print(f"✓ Repository created: https://huggingface.co/datasets/{repo_id}")

        # Upload files
        files_to_upload = [
            ('train.jsonl', 'Training data'),
            ('valid.jsonl', 'Validation data'),
            ('data_stats.json', 'Dataset statistics'),
            ('README.md', 'Dataset card')
        ]

        for filename, description in files_to_upload:
            file_path = dataset_dir / filename
            if file_path.exists():
                print(f"\nUploading {filename} ({description})...")
                file_size_mb = file_path.stat().st_size / 1024 / 1024
                print(f"  Size: {file_size_mb:.1f} MB")

                upload_file(
                    path_or_fileobj=str(file_path),
                    path_in_repo=filename,
                    repo_id=repo_id,
                    repo_type="dataset"
                )
                print(f"✓ Uploaded: {filename}")
            else:
                print(f"⚠ File not found: {filename}")

        print("\n" + "="*60)
        print("✓ Dataset uploaded successfully!")
        print("="*60)
        print(f"\nView your dataset at:")
        print(f"https://huggingface.co/datasets/{repo_id}")
        print(f"\nLoad in Python:")
        print(f"```python")
        print(f"from datasets import load_dataset")
        print(f"dataset = load_dataset('{repo_id}')")
        print(f"```")

    except Exception as e:
        print(f"\n✗ Error uploading dataset: {e}")
        print("\nMake sure you're logged in with: hf auth login")
        raise


def main():
    parser = argparse.ArgumentParser(
        description='Upload NIST training dataset to Hugging Face'
    )
    parser.add_argument(
        '--dataset-dir',
        type=Path,
        default=Path('data/training'),
        help='Directory containing train.jsonl and valid.jsonl'
    )
    parser.add_argument(
        '--name',
        default='nist-cybersecurity-training',
        help='Dataset name on Hugging Face'
    )
    parser.add_argument(
        '--username',
        help='Hugging Face username (will prompt if not provided)'
    )
    parser.add_argument(
        '--private',
        action='store_true',
        help='Create a private dataset'
    )

    args = parser.parse_args()

    # Verify dataset directory exists
    if not args.dataset_dir.exists():
        print(f"Error: Dataset directory not found: {args.dataset_dir}")
        return 1

    # Check for required files
    required_files = ['train.jsonl', 'valid.jsonl', 'data_stats.json']
    missing_files = [f for f in required_files if not (args.dataset_dir / f).exists()]

    if missing_files:
        print(f"Error: Missing required files: {', '.join(missing_files)}")
        return 1

    # Upload dataset (auto-confirm if username was provided)
    upload_dataset(
        dataset_name=args.name,
        dataset_dir=args.dataset_dir,
        hf_username=args.username,
        private=args.private,
        auto_confirm=args.username is not None
    )

    return 0


if __name__ == '__main__':
    exit(main())
