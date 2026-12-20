"""CLI helper to rebuild and query the local hybrid RAG index."""

from __future__ import annotations

import argparse
import json

from src.config import get_settings
from src.rag.retriever import HybridRetriever


def main() -> None:
    parser = argparse.ArgumentParser(description="Build or query the PQC Chatbot hybrid RAG index.")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild the persisted index from source docs.")
    parser.add_argument("--query", type=str, default="", help="Optional test query to run after indexing.")
    parser.add_argument("--vendor", type=str, default=None)
    parser.add_argument("--product", type=str, default=None)
    parser.add_argument("--level", type=str, default=None)
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()

    settings = get_settings()
    retriever = HybridRetriever.build_or_load(
        settings.curriculum_dir,
        settings.vendor_packs_dir,
        settings.index_dir,
        rebuild=args.rebuild,
    )
    print(f"Index ready at {settings.index_dir / 'chunks.json'} ({len(retriever.chunks)} chunks).")

    if args.query:
        results = retriever.search(
            args.query,
            top_k=args.top_k,
            vendor=args.vendor,
            product=args.product,
            level=args.level,
        )
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
