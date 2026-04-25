#!/usr/bin/env python3
"""
Upload a raw NIST PDF corpus to Hugging Face.
"""

import argparse
from datetime import date
from pathlib import Path

from huggingface_hub import HfApi, create_repo, get_token

DEFAULT_REPO_NAME = "nist-publications-raw"
DEFAULT_RAW_DATA_DIR = Path("data/raw")
DEFAULT_TRAINING_DATASET = "ethanolivertroy/nist-cybersecurity-training"
DEFAULT_CODE_REPO = "https://github.com/hackIDLE/nist-cybersecurity-mlx-pipeline.git"


def get_file_size_mb(filepath: Path) -> float:
    """Get file size in MB."""
    return filepath.stat().st_size / (1024 * 1024)


def format_total_size(total_size_mb: float) -> str:
    """Format dataset size for the generated card."""
    if total_size_mb >= 1024:
        return f"{total_size_mb / 1024:.2f} GB"
    return f"{total_size_mb:.1f} MB"


def checkout_dir_name(repo_url: str) -> str:
    """Return the local folder name for a git clone URL."""
    return repo_url.rstrip("/").split("/")[-1].removesuffix(".git")


def create_dataset_card(
    repo_id: str,
    linked_training_dataset: str,
    pdf_count: int,
    total_size_mb: float,
    code_repo: str,
) -> str:
    """Generate a dataset card from the current local snapshot."""
    training_url = f"https://huggingface.co/datasets/{linked_training_dataset}"
    checkout_dir = checkout_dir_name(code_repo)
    today = date.today().isoformat()

    return f"""---
license: cc0-1.0
task_categories:
- text-generation
- question-answering
language:
- en
tags:
- cybersecurity
- nist
- compliance
- security-controls
- regulations
---

# NIST Publications - Raw PDFs

This dataset contains **{pdf_count} original NIST PDFs** in the same raw form used to build the linked training corpus: [{linked_training_dataset}]({training_url}).

## Dataset Description

The files in this dataset are the raw inputs for the NIST pipeline in the public hackIDLE codebase. Nothing here is extracted or cleaned up yet. If you want to rerun the workflow yourself, start here.

### Contents

- `{pdf_count}` PDF documents
- `metadata.json` when present
- raw files downloaded from the NIST Computer Security Resource Center

## Data Pipeline

This raw dataset is the first step in the full pipeline:

1. Raw PDFs (this dataset)
2. Extraction with Docling and fallback parsers
3. Training data preparation
4. Training dataset: [{linked_training_dataset}]({training_url})

## Usage

### Load the dataset

```python
from datasets import load_dataset

dataset = load_dataset("{repo_id}")
```

### Download one file

```python
from huggingface_hub import hf_hub_download

pdf_path = hf_hub_download(
    repo_id="{repo_id}",
    filename="example.pdf",
    repo_type="dataset"
)
```

## Reproduction

To download a fresh copy of the raw corpus from NIST:

```bash
git clone {code_repo}
cd {checkout_dir}
python src/download_all_nist.py --output data/raw
```

## Related Resources

- Training dataset: [{linked_training_dataset}]({training_url})
- GitHub repo: [hackIDLE/nist-cybersecurity-mlx-pipeline](https://github.com/hackIDLE/nist-cybersecurity-mlx-pipeline)

## License

**CC0 1.0 Universal (Public Domain)**

NIST publications are works of the United States Government and are in the public domain.

## Dataset Statistics

- **Total Size**: {format_total_size(total_size_mb)}
- **Document Count**: {pdf_count}
- **Format**: PDF
- **README Generated**: {today}
"""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Upload raw NIST PDFs to Hugging Face"
    )
    parser.add_argument(
        "--username",
        help="Hugging Face username or organization name (will prompt if not provided)",
    )
    parser.add_argument(
        "--repo-name",
        default=DEFAULT_REPO_NAME,
        help=f"Dataset repo name (default: {DEFAULT_REPO_NAME})",
    )
    parser.add_argument(
        "--raw-dir",
        type=Path,
        default=DEFAULT_RAW_DATA_DIR,
        help=f"Directory containing raw PDFs (default: {DEFAULT_RAW_DATA_DIR})",
    )
    parser.add_argument(
        "--linked-training-dataset",
        default=DEFAULT_TRAINING_DATASET,
        help=f"Published training dataset to link from the raw corpus card (default: {DEFAULT_TRAINING_DATASET})",
    )
    parser.add_argument(
        "--code-repo",
        default=DEFAULT_CODE_REPO,
        help=f"Source repo URL to show in the dataset card (default: {DEFAULT_CODE_REPO})",
    )
    parser.add_argument(
        "--private",
        action="store_true",
        help="Create the dataset repo as private",
    )

    args = parser.parse_args()

    username = args.username
    if not username:
        username = input("Enter your Hugging Face username or organization: ").strip()
    if not username:
        print("Error: a Hugging Face username or organization is required.")
        return 1

    repo_id = f"{username}/{args.repo_name}"
    raw_dir = args.raw_dir

    print("=" * 60)
    print("Uploading Raw NIST PDFs to Hugging Face")
    print("=" * 60)
    print()

    if not raw_dir.exists():
        print(f"Error: raw data directory not found: {raw_dir}")
        return 1

    pdf_files = sorted(raw_dir.glob("*.pdf"))
    metadata_file = raw_dir / "metadata.json"

    print(f"Found {len(pdf_files)} PDF files")
    if metadata_file.exists():
        print("Found metadata.json")
    else:
        print("metadata.json not found. Only PDFs will be uploaded.")

    total_size_mb = sum(get_file_size_mb(pdf_file) for pdf_file in pdf_files)
    print(f"Total size: {format_total_size(total_size_mb)}")
    print()

    hf_token = get_token()
    if not hf_token:
        print("No Hugging Face token found.")
        print("Run: hf auth login")
        return 1

    api = HfApi(token=hf_token)

    print(f"Creating repository: {repo_id}")
    try:
        create_repo(
            repo_id=repo_id,
            token=hf_token,
            private=args.private,
            exist_ok=True,
            repo_type="dataset",
        )
        print(f"Repository ready: {repo_id}")
    except Exception as exc:
        print(f"Error creating repository: {exc}")
        return 1

    print()
    print("Creating dataset card...")
    readme_content = create_dataset_card(
        repo_id=repo_id,
        linked_training_dataset=args.linked_training_dataset,
        pdf_count=len(pdf_files),
        total_size_mb=total_size_mb,
        code_repo=args.code_repo,
    )
    readme_path = raw_dir / "README.md"
    readme_path.write_text(readme_content, encoding="utf-8")
    print("Dataset card created")

    try:
        api.upload_file(
            path_or_fileobj=str(readme_path),
            path_in_repo="README.md",
            repo_id=repo_id,
            token=hf_token,
            repo_type="dataset",
            commit_message="Add dataset card",
        )
        print("Dataset card uploaded")
    except Exception as exc:
        print(f"Upload failed: {exc}")
        return 1

    print()

    if metadata_file.exists():
        print("Uploading metadata.json...")
        try:
            api.upload_file(
                path_or_fileobj=str(metadata_file),
                path_in_repo="metadata.json",
                repo_id=repo_id,
                token=hf_token,
                repo_type="dataset",
                commit_message="Add metadata with document information",
            )
            print("metadata.json uploaded")
        except Exception as exc:
            print(f"metadata.json upload failed: {exc}")

    print()
    print(f"Uploading {len(pdf_files)} PDF files...")
    print()

    uploaded = 0
    failed = 0

    for index, pdf_file in enumerate(pdf_files, 1):
        size_mb = get_file_size_mb(pdf_file)
        print(f"[{index}/{len(pdf_files)}] Uploading {pdf_file.name} ({size_mb:.1f} MB)...")

        try:
            api.upload_file(
                path_or_fileobj=str(pdf_file),
                path_in_repo=pdf_file.name,
                repo_id=repo_id,
                token=hf_token,
                repo_type="dataset",
                commit_message=f"Add {pdf_file.name}",
            )
            uploaded += 1
            print("  Uploaded")
        except Exception as exc:
            failed += 1
            print(f"  Failed: {exc}")

    print()
    print("=" * 60)
    print("Upload Complete")
    print("=" * 60)
    print(f"Uploaded: {uploaded} PDFs")
    if failed:
        print(f"Failed: {failed} PDFs")
    print(f"Dataset URL: https://huggingface.co/datasets/{repo_id}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
