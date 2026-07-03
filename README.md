# datagovmy-bm-bench

Does Claude drift into Bahasa Indonesia less than GPT-4.1 on Bahasa Malaysia queries, for [data.gov.my](https://data.gov.my)'s actual docs-assistant prompt? A small, runnable benchmark, not a claim.

## Why this exists

[datagovmy-ai](https://github.com/data-gov-my/datagovmy-ai) is the RAG-based documentation assistant behind Malaysia's open data portal. Its README names an open, unsolved problem:

> Bahasa Malaysia (BM) language support - in our testing with BM queries, OpenAI models tend to lean towards responses that sound more like Bahasa Indonesia despite our best efforts in prompting.

Their system prompt (`src/assistant/prompts.py`) confirms there's no special BM/BI handling: the only instruction is "You may only be prompted in both English and Malay, answer in the language you are spoken to." Whatever's happening is a model behavior, not a missing prompt rule.

This repo tests that specific, named problem, using their actual prompt and actual documentation, not a synthetic approximation of it.

## What this actually does

1. Reproduces `datagovmy-ai`'s real system prompt verbatim (`QA_DOCS_PREFIX` + `QA_SUFFIX_NEW` from their `prompts.py`, MIT-licensed, Copyright (c) 2024 Government of Malaysia).
2. Fills the `{context}` slot with real Bahasa Malaysia API documentation pulled from [datagovmy-front](https://github.com/data-gov-my/datagovmy-front) (`quickstart.ms.mdx`, `rate-limit.ms.mdx`, `request-query.ms.mdx`, `faq.ms.mdx`, `data-catalogue.ms.mdx`), the same `.ms.mdx` files their own pipeline indexes.
3. Sends 15 realistic Bahasa Malaysia developer questions about the API through that exact prompt to both `gpt-4.1` (the model `datagovmy-ai`'s `chain.py` actually uses, at the same `temperature=0`) and Claude.
4. Scores each response for lexical drift toward Bahasa Indonesia using a small marker word list (see below), and reports totals per provider.

## Build and run

```bash
python -m venv .venv
.venv/Scripts/activate  # or source .venv/bin/activate on macOS/Linux
pip install -e ".[dev]"
pytest  # scorer and query-design tests, no API key needed
```

Running the actual benchmark needs both keys set as environment variables (never pasted into a script or committed):

```bash
export OPENAI_API_KEY=...
export ANTHROPIC_API_KEY=...
python -m datagovmy_bm_bench.runner
```

This makes 30 real, billed API calls (15 queries x 2 providers). Results are written to `benchmarks/results/<timestamp>.csv` and a summary table prints to stdout.

## Scoring methodology

`markers.py` tracks 14 BM/BI term pairs where the two languages genuinely use different words for the same concept in this domain (`boleh`/`bisa`, `kerajaan`/`pemerintah`, `muat turun`/`unduh`, `laman web`/`situs web`, `percuma`/`gratis`, `maklumat`/`informasi`, `pautan`/`tautan`, and others), confirmed against `datagovmy-ai`'s own published BM documentation so the "correct" side of each pair reflects how the Malaysian government itself writes, not a textbook rule. A response's BM/BI hit counts and `bi_drift_ratio` (`bi_hits / (bm_hits + bi_hits)`) come from simple, case-insensitive, whole-word matching.

This is a heuristic, not a language classifier, and it's deliberately conservative: ambiguous words used informally in both languages (`tapi`, `tak`) are left out entirely to keep false positives low, rather than padding the list for a bigger sample size. It also only catches vocabulary-level drift, not grammar, spelling conventions, or tone. Every query is checked (`tests/test_queries.py`) to contain at least one tracked BM marker and zero BI markers, so the query set itself can't accidentally bias the result before either model even responds.

Read the actual response text in the output CSV before trusting the ratio on any individual query. A 0.5 ratio from one matched word each way is a much weaker signal than a 0.5 ratio from five matched words each way.

## Results

One run so far, 15 queries, both providers: 0 tracked BI markers in any response, from either model. GPT-4.1 used 83 BM markers total across its 15 answers, Claude used 63. Both stayed in correct, fluent Bahasa Malaysia the whole way through.

This does not confirm the hypothesis. The documented drift didn't reproduce here, and a few things could explain that. Fifteen queries and one run is a small sample. The context fed to both models is dense, official, entirely-BM documentation pulled straight from `datagovmy-ai`'s own repo, which may anchor the model harder toward BM than whatever their production retrieval actually surfaces on a given query. Their original complaint may also be tied to a prompt version, a temperature setting, or specific queries this repo doesn't happen to cover. None of that is proof the problem doesn't exist, just that this attempt didn't catch it.

## Fairness notes

- Same system prompt, same retrieved context, same query set for both providers. GPT-4.1 runs at `temperature=0`, matching `datagovmy-ai`'s own `chain.py`. Claude does not: current Claude 5-family models reject a `temperature` parameter outright (confirmed empirically, the API returns a 400 for it), so Claude runs at its default. This is a real asymmetry, not a rounding error, disclosed here rather than silently dropped from the call.
- `gpt-4.1` is what `datagovmy-ai` actually runs today, not a strawman older model.
- Claude's default here is `claude-sonnet-5`; that's a judgment call (comparable general-purpose tier to `gpt-4.1`), not a cherry-picked one, and it's a one-line change in `providers.py` if a different comparison is more useful.
- This only tests the answer-generation call. `datagovmy-ai`'s `chain.py` also runs `gpt-4.1-mini` for query expansion and query rewriting; those aren't benchmarked here since the documented complaint is specifically about answer language, not retrieval quality.

## Limitations

- 15 queries is enough to see a pattern, not enough to be a statistically rigorous study. Treat results as a signal worth investigating further, not a final verdict.
- The marker word list is hand-curated and domain-specific to government/API documentation; it would need different terms for other domains.
- This doesn't test `datagovmy-ai`'s actual production retrieval (real Chroma vectorstore, real embedding-based search over their full docs), only a fixed set of `.mdx` files loaded directly. Retrieval quality itself isn't part of what's being measured here, only how each model's generation handles BM given the same context.
- The aggregate finding is written up above, but raw per-query CSVs (`benchmarks/results/*.csv`) are gitignored. The full response text matters more than the count on any single query, and a raw CSV loses the run's date, model snapshot, and cost context that make a number meaningful months later.
