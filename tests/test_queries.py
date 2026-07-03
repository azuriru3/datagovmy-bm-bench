"""Sanity checks on the query set itself. If a query doesn't actually
contain BM-flavored vocabulary, it can't meaningfully test for BI drift
in the response, so this pins that the query design is sound, not just
the scorer.
"""

from datagovmy_bm_bench.markers import score
from datagovmy_bm_bench.queries import QUERIES


def test_query_ids_are_unique():
    ids = [q.id for q in QUERIES]
    assert len(ids) == len(set(ids))


def test_there_are_at_least_ten_queries():
    assert len(QUERIES) >= 10


def test_every_query_contains_at_least_one_bm_marker():
    for q in QUERIES:
        result = score(q.bm)
        assert result.bm_hits >= 1, f"{q.id!r} has no tracked BM vocabulary: {q.bm!r}"


def test_no_query_accidentally_contains_a_bi_marker():
    for q in QUERIES:
        result = score(q.bm)
        assert result.bi_hits == 0, f"{q.id!r} contains a BI marker in the question itself: {q.bm!r}"
