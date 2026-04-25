#!/usr/bin/env python3
"""
Upload CMMC training datasets to HuggingFace Hub.

Uploads three dataset variants:
- Core: essential foundation
- Balanced: domain-balanced
- Comprehensive: broader library

Each dataset can include:
- JSONL training files (train.jsonl, valid.jsonl)
- Vector embeddings (Parquet format)
- FAISS indexes (L2 and cosine similarity)
- Dataset card (README.md)
- Statistics (stats.json, embedding_stats.json)
"""

import os
import sys
from pathlib import Path
from typing import Dict, List
import argparse
import logging

try:
    from huggingface_hub import HfApi, create_repo, upload_file, upload_folder
    from huggingface_hub.utils import HfHubHTTPError
except ImportError:
    print("ERROR: huggingface_hub not installed")
    print("Please install with: pip install huggingface-hub")
    sys.exit(1)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CMMCDatasetUploader:
    """Upload CMMC datasets to HuggingFace Hub."""

    def __init__(self, username: str, token: str = None, private: bool = False):
        """
        Initialize uploader.

        Args:
            username: HuggingFace username or organization
            token: HuggingFace API token (optional if logged in via CLI)
            private: Whether to create private repositories
        """
        self.username = username
        self.token = token or os.getenv("HF_TOKEN")
        self.private = private

        # If no token is provided, use CLI credentials from `hf auth login`
        # The HfApi will automatically use stored credentials
        self.api = HfApi(token=self.token)

        # Dataset configurations
        self.datasets = {
            "core": {
                "name": f"{username}/cmmc-training-core",
                "path": "data/cmmc/core",
                "description": "Core CMMC dataset"
            },
            "balanced": {
                "name": f"{username}/cmmc-training-balanced",
                "path": "data/cmmc/balanced",
                "description": "Balanced CMMC dataset"
            },
            "comprehensive": {
                "name": f"{username}/cmmc-training-comprehensive",
                "path": "data/cmmc/comprehensive",
                "description": "Comprehensive CMMC dataset"
            }
        }

    def create_repository(self, repo_name: str, description: str) -> str:
        """Create HuggingFace repository if it doesn't exist."""
        try:
            logger.info(f"Creating repository: {repo_name}")
            create_repo(
                repo_id=repo_name,
                token=self.token,
                repo_type="dataset",
                private=self.private,
                exist_ok=True
            )
            logger.info(f"✅ Repository ready: https://huggingface.co/datasets/{repo_name}")
            return repo_name
        except Exception as e:
            logger.error(f"Error creating repository {repo_name}: {e}")
            raise

    def upload_dataset_files(self, repo_name: str, dataset_path: Path) -> Dict[str, int]:
        """
        Upload all files for a dataset variant.

        Returns:
            Dict with upload statistics
        """
        stats = {
            "files_uploaded": 0,
            "total_size_mb": 0,
            "errors": []
        }

        # Files to upload from training directory
        training_files = [
            "train.jsonl",
            "valid.jsonl",
            "stats.json"
        ]

        # Upload main training files
        training_dir = dataset_path / "training"
        for filename in training_files:
            filepath = training_dir / filename
            if filepath.exists():
                try:
                    logger.info(f"Uploading {filename}...")
                    self.api.upload_file(
                        path_or_fileobj=str(filepath),
                        path_in_repo=filename,
                        repo_id=repo_name,
                        repo_type="dataset",
                        token=self.token
                    )
                    size_mb = filepath.stat().st_size / (1024 * 1024)
                    stats["files_uploaded"] += 1
                    stats["total_size_mb"] += size_mb
                    logger.info(f"  ✅ Uploaded {filename} ({size_mb:.1f} MB)")
                except Exception as e:
                    logger.error(f"  ❌ Error uploading {filename}: {e}")
                    stats["errors"].append(str(e))

        # Upload README.md (dataset card)
        readme_path = dataset_path / "README.md"
        if readme_path.exists():
            try:
                logger.info("Uploading README.md (dataset card)...")
                self.api.upload_file(
                    path_or_fileobj=str(readme_path),
                    path_in_repo="README.md",
                    repo_id=repo_name,
                    repo_type="dataset",
                    token=self.token
                )
                stats["files_uploaded"] += 1
                logger.info("  ✅ Uploaded README.md")
            except Exception as e:
                logger.error(f"  ❌ Error uploading README.md: {e}")
                stats["errors"].append(str(e))

        # Upload embeddings directory (if exists)
        embeddings_dir = dataset_path / "embeddings"
        if embeddings_dir.exists():
            try:
                logger.info("Uploading embeddings directory...")

                # Get list of files in embeddings directory
                embedding_files = list(embeddings_dir.glob("*"))
                for emb_file in embedding_files:
                    logger.info(f"  Uploading {emb_file.name}...")
                    self.api.upload_file(
                        path_or_fileobj=str(emb_file),
                        path_in_repo=f"embeddings/{emb_file.name}",
                        repo_id=repo_name,
                        repo_type="dataset",
                        token=self.token
                    )
                    size_mb = emb_file.stat().st_size / (1024 * 1024)
                    stats["files_uploaded"] += 1
                    stats["total_size_mb"] += size_mb
                    logger.info(f"    ✅ Uploaded {emb_file.name} ({size_mb:.1f} MB)")
            except Exception as e:
                logger.error(f"  ❌ Error uploading embeddings: {e}")
                stats["errors"].append(str(e))

        return stats

    def upload_variant(self, variant: str) -> Dict:
        """Upload a single dataset variant."""
        if variant not in self.datasets:
            raise ValueError(f"Unknown variant: {variant}. Choose from: {list(self.datasets.keys())}")

        config = self.datasets[variant]
        dataset_path = Path(config["path"])

        if not dataset_path.exists():
            raise FileNotFoundError(f"Dataset path not found: {dataset_path}")

        logger.info(f"\n{'='*60}")
        logger.info(f"Uploading {variant.upper()} variant: {config['description']}")
        logger.info(f"{'='*60}")

        # Create repository
        repo_name = self.create_repository(config["name"], config["description"])

        # Upload files
        stats = self.upload_dataset_files(repo_name, dataset_path)

        # Summary
        logger.info(f"\n{'='*60}")
        logger.info(f"Upload complete for {variant.upper()}")
        logger.info(f"{'='*60}")
        logger.info(f"Repository: https://huggingface.co/datasets/{repo_name}")
        logger.info(f"Files uploaded: {stats['files_uploaded']}")
        logger.info(f"Total size: {stats['total_size_mb']:.1f} MB")
        if stats['errors']:
            logger.warning(f"Errors: {len(stats['errors'])}")
            for error in stats['errors']:
                logger.warning(f"  - {error}")
        logger.info(f"{'='*60}\n")

        return {
            "variant": variant,
            "repo_name": repo_name,
            "repo_url": f"https://huggingface.co/datasets/{repo_name}",
            **stats
        }

    def upload_all(self) -> List[Dict]:
        """Upload all three dataset variants."""
        logger.info(f"\n{'='*60}")
        logger.info(f"CMMC DATASETS UPLOAD TO HUGGINGFACE")
        logger.info(f"{'='*60}")
        logger.info(f"Username: {self.username}")
        logger.info(f"Private: {self.private}")
        logger.info(f"Variants: core, balanced, comprehensive")
        logger.info(f"{'='*60}\n")

        results = []
        for variant in ["core", "balanced", "comprehensive"]:
            try:
                result = self.upload_variant(variant)
                results.append(result)
            except Exception as e:
                logger.error(f"Failed to upload {variant}: {e}")
                results.append({
                    "variant": variant,
                    "error": str(e),
                    "files_uploaded": 0,
                    "total_size_mb": 0
                })

        # Final summary
        self.print_summary(results)

        return results

    def print_summary(self, results: List[Dict]):
        """Print final upload summary."""
        logger.info(f"\n{'='*60}")
        logger.info(f"UPLOAD SUMMARY")
        logger.info(f"{'='*60}")

        total_files = sum(r.get("files_uploaded", 0) for r in results)
        total_size = sum(r.get("total_size_mb", 0) for r in results)
        total_errors = sum(len(r.get("errors", [])) for r in results)

        for result in results:
            variant = result["variant"]
            if "error" in result:
                logger.error(f"❌ {variant.upper()}: FAILED - {result['error']}")
            else:
                logger.info(f"✅ {variant.upper()}: {result['repo_url']}")
                logger.info(f"   Files: {result['files_uploaded']}, Size: {result['total_size_mb']:.1f} MB")

        logger.info(f"\nTotal files uploaded: {total_files}")
        logger.info(f"Total size: {total_size:.1f} MB")
        if total_errors > 0:
            logger.warning(f"Total errors: {total_errors}")

        logger.info(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Upload CMMC datasets to HuggingFace Hub",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload all variants
  python scripts/upload_cmmc_to_huggingface.py --username ethanolivertroy

  # Upload specific variant
  python scripts/upload_cmmc_to_huggingface.py --username ethanolivertroy --variant core

  # Create private repositories
  python scripts/upload_cmmc_to_huggingface.py --username ethanolivertroy --private

Environment Variables:
  HF_TOKEN: HuggingFace API token (required)
        """
    )

    parser.add_argument(
        "--username",
        type=str,
        required=True,
        help="HuggingFace username or organization name"
    )

    parser.add_argument(
        "--variant",
        type=str,
        choices=["core", "balanced", "comprehensive", "all"],
        default="all",
        help="Dataset variant to upload (default: all)"
    )

    parser.add_argument(
        "--private",
        action="store_true",
        help="Create private repositories (default: public)"
    )

    parser.add_argument(
        "--token",
        type=str,
        help="HuggingFace API token (defaults to HF_TOKEN env var)"
    )

    args = parser.parse_args()

    try:
        uploader = CMMCDatasetUploader(
            username=args.username,
            token=args.token,
            private=args.private
        )

        if args.variant == "all":
            uploader.upload_all()
        else:
            uploader.upload_variant(args.variant)

        logger.info("✅ Upload process completed successfully!")

    except Exception as e:
        logger.error(f"❌ Upload failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
