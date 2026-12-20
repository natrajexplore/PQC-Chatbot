"""Hybrid RAG index (dense TF-IDF/embedding + Okapi BM25 + Reciprocal Rank Fusion)."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

from src.rag.loader import DocumentChunk, load_all_chunks

try:
    from rank_bm25 import BM25Okapi  # type: ignore
except ImportError:  # pragma: no cover - stdlib Okapi BM25 fallback
    BM25Okapi = None


_TOKEN_RE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._/-]*")


def tokenize(text: str) -> list[str]:
    """Tokenize text preserving CLI/RFC tokens like 'ios-xe', 'rfc', '8784', 'aes-gcm-256'."""
    tokens: list[str] = []
    for match in _TOKEN_RE.findall(text.lower()):
        tokens.append(match)
        if "-" in match or "/" in match or "." in match:
            for part in re.split(r"[-/.]", match):
                if part and part != match:
                    tokens.append(part)
    return tokens


def _char_ngrams(text: str, n: int = 3) -> list[str]:
    normalized = re.sub(r"\s+", " ", text.lower()).strip()
    if len(normalized) < n:
        return [normalized] if normalized else []
    return [normalized[i : i + n] for i in range(len(normalized) - n + 1)]


def _normalize_filter(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip().lower()
    return cleaned if cleaned and cleaned != "all" else None


class HybridRetriever:
    """Persistent local hybrid retriever combining lexical BM25 and dense cosine similarity."""

    def __init__(self, chunks: list[DocumentChunk]) -> None:
        self.chunks = chunks
        self._doc_tokens: list[list[str]] = [
            tokenize(f"{c.title} {c.section} {c.standard} {c.vendor} {c.product} {c.text}")
            for c in chunks
        ]
        self._bm25 = BM25Okapi(self._doc_tokens) if (BM25Okapi and self._doc_tokens) else None
        self._avg_dl = (
            sum(len(t) for t in self._doc_tokens) / len(self._doc_tokens)
            if self._doc_tokens
            else 0.0
        )
        self._token_df: Counter[str] = Counter()
        for tokens in self._doc_tokens:
            for tok in set(tokens):
                self._token_df[tok] += 1

        # Build lightweight semantic proxy vectors (word + char 3-gram TF-IDF, L2-normalized)
        self._ngram_df: Counter[str] = Counter()
        self._doc_ngrams: list[Counter[str]] = []
        for chunk in chunks:
            combined = f"{chunk.title} {chunk.section} {chunk.standard} {chunk.text}"
            feats = Counter(tokenize(combined))
            feats.update(_char_ngrams(combined, n=3))
            self._doc_ngrams.append(feats)
            for key in feats:
                self._ngram_df[key] += 1

        self._doc_vectors: list[dict[str, float]] = [
            self._to_tfidf_unit_vector(feats) for feats in self._doc_ngrams
        ]

    def _to_tfidf_unit_vector(self, counts: Counter[str]) -> dict[str, float]:
        n_docs = max(len(self.chunks), 1)
        vec: dict[str, float] = {}
        norm_sq = 0.0
        for term, tf in counts.items():
            df = self._ngram_df.get(term, 0)
            if df == 0:
                continue
            idf = math.log((n_docs + 1.0) / (df + 1.0)) + 1.0
            weight = (1.0 + math.log(tf)) * idf
            vec[term] = weight
            norm_sq += weight * weight
        norm = math.sqrt(norm_sq) or 1.0
        return {term: w / norm for term, w in vec.items()}

    def _bm25_scores(self, query_tokens: list[str], candidate_indices: list[int]) -> dict[int, float]:
        if not query_tokens or not candidate_indices:
            return {}
        if self._bm25 is not None:
            all_scores = self._bm25.get_scores(query_tokens)
            return {idx: float(all_scores[idx]) for idx in candidate_indices}

        # Standard Okapi BM25 fallback (k1=1.5, b=0.75)
        n_docs = len(self.chunks)
        k1 = 1.5
        b = 0.75
        scores: dict[int, float] = {}
        for idx in candidate_indices:
            doc_toks = self._doc_tokens[idx]
            dl = len(doc_toks) or 1
            tf_map = Counter(doc_toks)
            total = 0.0
            for q in query_tokens:
                tf = tf_map.get(q, 0)
                if tf == 0:
                    continue
                df = self._token_df.get(q, 0)
                idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
                denom = tf + k1 * (1.0 - b + b * dl / (self._avg_dl or 1.0))
                total += idf * (tf * (k1 + 1.0)) / denom
            scores[idx] = total
        return scores

    def _dense_scores(self, query: str, candidate_indices: list[int]) -> dict[int, float]:
        if not query.strip() or not candidate_indices:
            return {}
        q_feats = Counter(tokenize(query))
        q_feats.update(_char_ngrams(query, n=3))
        q_vec = self._to_tfidf_unit_vector(q_feats)
        scores: dict[int, float] = {}
        for idx in candidate_indices:
            d_vec = self._doc_vectors[idx]
            dot = sum(w * d_vec.get(term, 0.0) for term, w in q_vec.items())
            scores[idx] = dot
        return scores

    def _matches_filters(
        self,
        chunk: DocumentChunk,
        *,
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
        level: str | None = None,
        standard: str | None = None,
    ) -> bool:
        if vendor and chunk.vendor != vendor:
            return False
        if product and chunk.product != product:
            return False
        if level and chunk.level != level:
            return False
        if standard and standard not in chunk.standard.lower():
            return False
        if os_version:
            chunk_ver = chunk.os_version.lower()
            if chunk_ver != "all" and os_version not in chunk_ver:
                major = os_version.split(".")[0]
                if f"{major}." not in chunk_ver:
                    return False
        return True

    def search(
        self,
        query: str,
        *,
        top_k: int = 5,
        vendor: str | None = None,
        product: str | None = None,
        os_version: str | None = None,
        level: str | None = None,
        standard: str | None = None,
        rrf_k: int = 60,
    ) -> list[dict[str, Any]]:
        """Run filtered hybrid retrieval returning chunks with scores and provenance."""
        f_vendor = _normalize_filter(vendor)
        f_product = _normalize_filter(product)
        f_os_version = _normalize_filter(os_version)
        f_level = _normalize_filter(level)
        f_standard = _normalize_filter(standard)

        candidates = [
            idx
            for idx, chunk in enumerate(self.chunks)
            if self._matches_filters(
                chunk,
                vendor=f_vendor,
                product=f_product,
                os_version=f_os_version,
                level=f_level,
                standard=f_standard,
            )
        ]
        if not candidates or not query.strip():
            return []

        q_tokens = tokenize(query)
        bm25 = self._bm25_scores(q_tokens, candidates)
        dense = self._dense_scores(query, candidates)

        bm25_ranked = sorted(candidates, key=lambda i: bm25.get(i, 0.0), reverse=True)
        dense_ranked = sorted(candidates, key=lambda i: dense.get(i, 0.0), reverse=True)

        bm25_pos = {idx: rank for rank, idx in enumerate(bm25_ranked, start=1)}
        dense_pos = {idx: rank for rank, idx in enumerate(dense_ranked, start=1)}

        fused: list[tuple[float, int]] = []
        for idx in candidates:
            b_score = bm25.get(idx, 0.0)
            d_score = dense.get(idx, 0.0)
            if b_score <= 0.0 and d_score <= 0.0:
                continue
            rrf_score = (1.0 / (rrf_k + bm25_pos[idx])) + (1.0 / (rrf_k + dense_pos[idx]))
            fused.append((rrf_score, idx))

        fused.sort(key=lambda pair: pair[0], reverse=True)

        results: list[dict[str, Any]] = []
        for score, idx in fused[: max(top_k, 1)]:
            item = self.chunks[idx].to_dict()
            item["score"] = round(score, 6)
            item["bm25_score"] = round(bm25.get(idx, 0.0), 4)
            item["dense_score"] = round(dense.get(idx, 0.0), 4)
            results.append(item)
        return results

    def save_index(self, index_dir: Path) -> Path:
        """Persist indexed chunks as JSON under index_dir."""
        index_dir.mkdir(parents=True, exist_ok=True)
        index_file = index_dir / "chunks.json"
        payload = {"version": 1, "chunks": [c.to_dict() for c in self.chunks]}
        index_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return index_file

    @classmethod
    def load_index(cls, index_dir: Path) -> "HybridRetriever":
        """Load persisted chunks from index_dir."""
        index_file = index_dir / "chunks.json"
        data = json.loads(index_file.read_text(encoding="utf-8"))
        chunks = [DocumentChunk.from_dict(item) for item in data.get("chunks", [])]
        return cls(chunks)

    @classmethod
    def build_or_load(
        cls,
        curriculum_dir: Path,
        vendor_packs_dir: Path,
        index_dir: Path,
        *,
        rebuild: bool = False,
    ) -> "HybridRetriever":
        """Load cached index if available, otherwise build from source docs and persist."""
        index_file = index_dir / "chunks.json"
        if not rebuild and index_file.is_file():
            return cls.load_index(index_dir)
        chunks = load_all_chunks(curriculum_dir, vendor_packs_dir)
        retriever = cls(chunks)
        retriever.save_index(index_dir)
        return retriever
