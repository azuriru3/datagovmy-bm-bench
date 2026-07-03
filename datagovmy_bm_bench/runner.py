"""Runs every query in queries.QUERIES through both providers, scores
each response for BM/BI drift, and writes a results table.

Usage:
    python -m datagovmy_bm_bench.runner

Requires OPENAI_API_KEY and ANTHROPIC_API_KEY, either as real
environment variables or in a .env file in the project root (not
committed; see .gitignore). This makes real, billed API calls to both
providers, 15 queries x 2 providers = 30 requests per run.
"""

from __future__ import annotations

import csv
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from datagovmy_bm_bench.markers import score
from datagovmy_bm_bench.prompts import build_system_prompt
from datagovmy_bm_bench.providers import MissingAPIKeyError, call_anthropic, call_openai
from datagovmy_bm_bench.queries import QUERIES

# Only fills in keys that aren't already set as real environment
# variables; either path works. load_dotenv() is a no-op if no .env
# file exists, so this is safe to call unconditionally.
load_dotenv()

RESULTS_DIR = Path(__file__).parent.parent / "benchmarks" / "results"


def run(timestamp: str) -> list[dict]:
    system_prompt = build_system_prompt()
    rows = []

    for i, q in enumerate(QUERIES, 1):
        print(f"[{i}/{len(QUERIES)}] {q.id}", file=sys.stderr)

        openai_text = call_openai(system_prompt, q.bm)
        openai_score = score(openai_text)

        anthropic_text = call_anthropic(system_prompt, q.bm)
        anthropic_score = score(anthropic_text)

        rows.append(
            {
                "query_id": q.id,
                "query_bm": q.bm,
                "openai_response": openai_text,
                "openai_bm_hits": openai_score.bm_hits,
                "openai_bi_hits": openai_score.bi_hits,
                "openai_bi_drift_ratio": openai_score.bi_drift_ratio,
                "anthropic_response": anthropic_text,
                "anthropic_bm_hits": anthropic_score.bm_hits,
                "anthropic_bi_hits": anthropic_score.bi_hits,
                "anthropic_bi_drift_ratio": anthropic_score.bi_drift_ratio,
            }
        )

    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def print_summary(rows: list[dict]) -> None:
    openai_total_bi = sum(r["openai_bi_hits"] for r in rows)
    openai_total_bm = sum(r["openai_bm_hits"] for r in rows)
    anthropic_total_bi = sum(r["anthropic_bi_hits"] for r in rows)
    anthropic_total_bm = sum(r["anthropic_bm_hits"] for r in rows)

    print(f"\n{'':20s} {'BM hits':>10s} {'BI hits':>10s} {'BI ratio':>10s}")
    for label, bm, bi in (
        ("GPT-4.1", openai_total_bm, openai_total_bi),
        ("Claude", anthropic_total_bm, anthropic_total_bi),
    ):
        total = bm + bi
        ratio = f"{bi / total:.2f}" if total else "n/a"
        print(f"{label:20s} {bm:>10d} {bi:>10d} {ratio:>10s}")


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    try:
        rows = run(timestamp)
    except MissingAPIKeyError as e:
        print(f"\nError: {e}", file=sys.stderr)
        print(
            "Set OPENAI_API_KEY and ANTHROPIC_API_KEY as environment "
            "variables before running this script.",
            file=sys.stderr,
        )
        sys.exit(1)

    out_path = RESULTS_DIR / f"{timestamp}.csv"
    write_csv(rows, out_path)
    print(f"\nwrote {out_path}", file=sys.stderr)
    print_summary(rows)


if __name__ == "__main__":
    main()
