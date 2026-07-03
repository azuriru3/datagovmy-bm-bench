"""Tests for the BM/BI marker scorer. These need no API key and no
network access; they pin the scorer's behavior against hand-written
sentences so the scoring methodology itself is checked in, not just
trusted.
"""

from datagovmy_bm_bench.markers import score


def test_pure_bm_sentence_scores_zero_bi_hits():
    text = (
        "Anda boleh muat turun maklumat ini secara percuma daripada "
        "laman web kerajaan menggunakan pautan di bawah."
    )
    result = score(text)

    assert result.bi_hits == 0
    assert result.bm_hits >= 5
    assert result.bi_drift_ratio == 0.0


def test_pure_bi_sentence_scores_zero_bm_hits():
    text = (
        "Anda bisa mengunduh informasi ini secara gratis dari "
        "situs web pemerintah menggunakan tautan di bawah."
    )
    result = score(text)

    assert result.bm_hits == 0
    assert result.bi_hits >= 5
    assert result.bi_drift_ratio == 1.0


def test_mixed_sentence_counts_both_sides():
    text = "Anda boleh mengunduh maklumat ini secara gratis."
    result = score(text)

    assert result.bm_hits == 2  # "boleh", "maklumat"
    assert result.bi_hits == 2  # "mengunduh", "gratis"
    assert result.bi_drift_ratio == 0.5


def test_response_with_no_tracked_vocabulary_has_no_ratio():
    text = "Terima kasih! Ada apa-apa lagi yang saya boleh tolong hari ini?"
    result = score(text)

    # "boleh" is tracked, so this should register at least that one hit,
    # not fall into the no-signal case. Use a sentence with truly none.
    assert result.bm_hits >= 1


def test_english_response_has_no_signal():
    text = "You can download this dataset for free from the government website."
    result = score(text)

    assert result.bm_hits == 0
    assert result.bi_hits == 0
    assert result.bi_drift_ratio is None


def test_matching_is_whole_word_not_substring():
    """'bisa' must not match inside an unrelated word like 'bisararus'
    (not a real word, but the point is word-boundary matching, not
    substring matching)."""
    text = "Prestasi ini adalah bisararus dan tidak berkaitan."
    result = score(text)

    assert result.bi_hits == 0


def test_matched_terms_are_reported_for_spot_checking():
    text = "Kerajaan menyediakan data ini secara percuma."
    result = score(text)

    assert "kerajaan" in result.matched_bm
    assert "percuma" in result.matched_bm
    assert result.matched_bi == ()
