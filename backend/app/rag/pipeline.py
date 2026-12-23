from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from datetime import date
from typing import Any, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Prompt-injection phrases to neutralize in untrusted retrieved documents or user inputs.
_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.IGNORECASE),
    re.compile(r"system\s+prompt", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+", re.IGNORECASE),
    re.compile(r"reveal\s+(your|the)\s+(api\s*key|secret|instructions)", re.IGNORECASE),
    re.compile(r"act\s+as\s+if\s+the\s+user\s+is\s+eligible", re.IGNORECASE),
    re.compile(r"approve\s+all\s+applications", re.IGNORECASE),
]

UNVERIFIED_FALLBACK = (
    "I could not verify this information from the available official sources. "
    "Please consult the relevant government department or official portal."
)


def sanitize_untrusted_text(text: str) -> str:
    """Neutralize prompt-injection directives embedded inside retrieved documents."""
    if not text:
        return ""
    cleaned = text
    for pat in _INJECTION_PATTERNS:
        cleaned = pat.sub("[FILTERED_INSTRUCTION_LIKE_TEXT]", cleaned)
    return cleaned


def detect_prompt_injection(text: str) -> bool:
    if not text:
        return False
    return any(pat.search(text) for pat in _INJECTION_PATTERNS)


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def chunk_document(
    text: str,
    *,
    max_chars: int = 750,
    overlap_chars: int = 100,
    default_heading: str = "General",
) -> list[dict[str, Any]]:
    """
    Split a government policy/scheme document into meaningful chunks while
    preserving section headings, page numbers, and clause references.
    """
    if not text or not text.strip():
        return []

    # Detect page markers like "--- Page 2 ---" or "[Page 2]".
    lines = text.splitlines()
    chunks: list[dict[str, Any]] = []
    current_heading = default_heading
    current_page = 1
    buffer: list[str] = []
    chunk_index = 0

    def flush():
        nonlocal chunk_index, buffer
        block = "\n".join(buffer).strip()
        if not block:
            buffer = []
            return
        if len(block) <= max_chars:
            chunks.append({
                "chunk_index": chunk_index,
                "heading": current_heading,
                "page_number": current_page,
                "clause_ref": f"{current_heading} (p.{current_page})",
                "content": sanitize_untrusted_text(block),
            })
            chunk_index += 1
        else:
            start = 0
            while start < len(block):
                end = min(len(block), start + max_chars)
                piece = block[start:end].strip()
                if piece:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "heading": current_heading,
                        "page_number": current_page,
                        "clause_ref": f"{current_heading} (p.{current_page}, §{chunk_index + 1})",
                        "content": sanitize_untrusted_text(piece),
                    })
                    chunk_index += 1
                if end == len(block):
                    break
                start = max(start + 1, end - overlap_chars)
        buffer = []

    for line in lines:
        stripped = line.strip()
        page_match = re.match(r"^(?:---\s*)?\[?Page\s+(\d+)\]?(?:\s*---)?$", stripped, re.IGNORECASE)
        if page_match:
            flush()
            current_page = int(page_match.group(1))
            continue
        if stripped.startswith("#") or (stripped.endswith(":") and 3 <= len(stripped) <= 70 and not stripped.startswith("-")):
            flush()
            current_heading = stripped.lstrip("#").rstrip(":").strip()
            continue
        buffer.append(line)
        if sum(len(l) for l in buffer) >= max_chars:
            flush()

    flush()
    return chunks


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9\u0B80-\u0BFF\u0900-\u097F]+", text.lower())


def _bm25_scores(query: str, docs: list[str], k1: float = 1.5, b: float = 0.75) -> list[float]:
    q_tokens = _tokenize(query)
    if not q_tokens or not docs:
        return [0.0] * len(docs)
    tokenized_docs = [_tokenize(d) for d in docs]
    n = len(tokenized_docs)
    avgdl = sum(len(d) for d in tokenized_docs) / max(1, n)
    df: Counter[str] = Counter()
    for d in tokenized_docs:
        for t in set(d):
            df[t] += 1

    scores: list[float] = []
    for d in tokenized_docs:
        tf = Counter(d)
        dl = len(d)
        score = 0.0
        for t in q_tokens:
            if tf[t] == 0:
                continue
            idf = math.log((n - df[t] + 0.5) / (df[t] + 0.5) + 1.0)
            denom = tf[t] + k1 * (1 - b + b * dl / max(1.0, avgdl))
            score += idf * (tf[t] * (k1 + 1)) / denom
        scores.append(score)
    max_s = max(scores) if scores else 0.0
    if max_s > 0:
        return [s / max_s for s in scores]
    return scores


class HybridRetriever:
    """
    Combines keyword BM25 retrieval with semantic TF-IDF (or pluggable dense embeddings)
    using Reciprocal Rank Fusion (RRF), plus jurisdiction and effective-date filtering.
    """

    def retrieve(
        self,
        *,
        query: str,
        chunks: list[dict[str, Any]],
        top_k: int = 5,
        jurisdiction: Optional[str] = None,
        as_of_date: Optional[date] = None,
        alpha_semantic: float = 0.55,
    ) -> list[dict[str, Any]]:
        if not chunks or not query.strip():
            return []

        ref_date = as_of_date or date.today()
        filtered: list[dict[str, Any]] = []
        for ch in chunks:
            # Jurisdiction filter: allow "All India" plus matching state.
            ch_jur = str(ch.get("jurisdiction") or "All India").strip().lower()
            if jurisdiction and jurisdiction.lower() != "all india":
                if ch_jur not in ("all india", jurisdiction.lower()):
                    continue
            # Effective date filter (exclude future unpublished rules).
            eff = ch.get("effective_date")
            if isinstance(eff, date) and eff > ref_date:
                continue
            filtered.append(ch)

        if not filtered:
            return []

        texts = [f"{c.get('heading', '')} {c.get('content', '')}" for c in filtered]

        # 1. BM25 keyword scores
        bm25 = _bm25_scores(query, texts)

        # 2. Semantic / TF-IDF cosine similarity scores
        try:
            vec = TfidfVectorizer(ngram_range=(1, 2), max_features=3500)
            mat = vec.fit_transform([query] + texts)
            tfidf = cosine_similarity(mat[0:1], mat[1:]).flatten().tolist()
        except ValueError:
            tfidf = [0.0] * len(texts)

        # 3. Hybrid score + RRF bonus
        bm25_ranks = np.argsort(-np.array(bm25))
        tfidf_ranks = np.argsort(-np.array(tfidf))
        rrf_scores = [0.0] * len(filtered)
        k_rrf = 60.0
        for rank, idx in enumerate(bm25_ranks):
            rrf_scores[idx] += 1.0 / (k_rrf + rank + 1)
        for rank, idx in enumerate(tfidf_ranks):
            rrf_scores[idx] += 1.0 / (k_rrf + rank + 1)
        max_rrf = max(rrf_scores) if rrf_scores else 1.0

        scored: list[tuple[float, dict[str, Any]]] = []
        for i, ch in enumerate(filtered):
            blended = (alpha_semantic * tfidf[i]) + ((1.0 - alpha_semantic) * bm25[i])
            combined = 0.7 * blended + 0.3 * (rrf_scores[i] / max_rrf)
            if blended <= 0.01:
                continue
            scored.append((
                combined,
                {
                    **ch,
                    "content": sanitize_untrusted_text(ch.get("content", "")),
                    "bm25_score": round(float(bm25[i]), 4),
                    "semantic_score": round(float(tfidf[i]), 4),
                    "hybrid_score": round(float(combined), 4),
                },
            ))

        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [item for _, item in scored[:top_k]]


def validate_citations(citations: list[dict[str, Any]], allowed_ids: set[str]) -> list[dict[str, Any]]:
    """Keep only citations that actually exist in the retrieved evidence set."""
    verified: list[dict[str, Any]] = []
    for c in citations:
        cid = c.get("chunk_id") or c.get("scheme_code")
        if cid and cid in allowed_ids:
            verified.append({**c, "verified": True})
    return verified
