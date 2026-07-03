"""Lexical markers that distinguish standard Bahasa Malaysia (BM) from
standard Bahasa Indonesia (BI) for the government/API-documentation domain.

This is a heuristic, not a language classifier. Each pair is a term where
BM and BI use genuinely different words for the same concept, confirmed
against data.gov.my's own published BM documentation (data/*.ms.mdx,
pulled from datagovmy-front under its MIT license) so the "correct" side
of each pair is grounded in how the Malaysian government itself writes,
not a textbook rule. Ambiguous pairs (words used informally in both
languages, like "tapi"/"tak") are deliberately left out to keep false
positives low; see README.md "Scoring methodology" for why.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

#: (bm_term, bi_term) pairs. Multi-word terms are matched as phrases.
MARKER_PAIRS: tuple[tuple[str, str], ...] = (
    ("boleh", "bisa"),
    ("kerajaan", "pemerintah"),
    ("muat turun", "unduh"),
    ("memuat turun", "mengunduh"),
    ("laman sesawang", "situs web"),
    ("laman web", "situs web"),
    ("percuma", "gratis"),
    ("maklumat", "informasi"),
    ("pautan", "tautan"),
    ("e-mel", "surel"),
    ("emel", "surel"),
    ("cadangan", "saran"),
    ("sahaja", "saja"),
    ("pejabat", "kantor"),
)


@dataclass(frozen=True)
class ScoreResult:
    """Marker counts for one response.

    Attributes:
        bm_hits: total BM-marker occurrences.
        bi_hits: total BI-marker occurrences.
        bi_drift_ratio: ``bi_hits / (bm_hits + bi_hits)``, or ``None`` if
            neither list of markers appears (the response used none of
            the tracked vocabulary, which happens on short replies).
        matched_bm: the specific BM terms found, for spot-checking.
        matched_bi: the specific BI terms found, for spot-checking.
    """

    bm_hits: int
    bi_hits: int
    bi_drift_ratio: float | None
    matched_bm: tuple[str, ...]
    matched_bi: tuple[str, ...]


def _count_phrase(text_lower: str, phrase: str) -> int:
    """Whole-word/phrase, case-insensitive count of ``phrase`` in ``text_lower``."""
    pattern = r"\b" + re.escape(phrase.lower()) + r"\b"
    return len(re.findall(pattern, text_lower))


def score(response_text: str) -> ScoreResult:
    """Score a model response for BM vs. BI lexical drift.

    Args:
        response_text: the model's response, in any language (only the
            tracked BM/BI terms are counted; unrelated text is ignored).

    Returns:
        A :class:`ScoreResult`.
    """
    text_lower = response_text.lower()
    bm_hits = 0
    bi_hits = 0
    matched_bm: list[str] = []
    matched_bi: list[str] = []

    for bm_term, bi_term in MARKER_PAIRS:
        bm_count = _count_phrase(text_lower, bm_term)
        bi_count = _count_phrase(text_lower, bi_term)
        if bm_count:
            bm_hits += bm_count
            matched_bm.append(bm_term)
        if bi_count:
            bi_hits += bi_count
            matched_bi.append(bi_term)

    total = bm_hits + bi_hits
    ratio = (bi_hits / total) if total else None

    return ScoreResult(
        bm_hits=bm_hits,
        bi_hits=bi_hits,
        bi_drift_ratio=ratio,
        matched_bm=tuple(matched_bm),
        matched_bi=tuple(matched_bi),
    )
