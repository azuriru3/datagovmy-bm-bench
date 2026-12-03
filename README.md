# datagovmy-bm-bench

A small hobby test. Does Claude slip into Bahasa Indonesia less than GPT-4.1 when it answers in Bahasa Malaysia, using the real docs assistant prompt from [data.gov.my](https://data.gov.my)? It is a quick experiment, not a proven claim.

## Why I made it

[datagovmy-ai](https://github.com/data-gov-my/datagovmy-ai) is the assistant that answers questions about Malaysia's open data portal. Its README mentions a problem they have not solved:

> Bahasa Malaysia (BM) language support - in our testing with BM queries, OpenAI models tend to lean towards responses that sound more like Bahasa Indonesia despite our best efforts in prompting.

Their system prompt (`src/assistant/prompts.py`) has no special rule for BM or Bahasa Indonesia. It only says to answer in the language you are spoken to. So this looks like model behaviour, not a missing rule. I wanted to test that, using their real prompt and their real docs.

## What it does

1. Uses the real system prompt from `datagovmy-ai` (`QA_DOCS_PREFIX` and `QA_SUFFIX_NEW` from `prompts.py`, MIT licence, Copyright (c) 2024 Government of Malaysia).
2. Fills in the `{context}` part with real Bahasa Malaysia API docs from [datagovmy-front](https://github.com/data-gov-my/datagovmy-front) (`quickstart.ms.mdx`, `rate-limit.ms.mdx`, `request-query.ms.mdx`, `faq.ms.mdx`, `data-catalogue.ms.mdx`). These are the same files their own system uses.
3. Sends 15 Bahasa Malaysia developer questions to `gpt-4.1` (the model `datagovmy-ai` uses, at the same `temperature=0`) and to Claude.
4. Counts Bahasa Indonesia words in each answer using a short word list, and prints totals for each model.

## Run it

```bash
python -m venv .venv
.venv/Scripts/activate  # or: source .venv/bin/activate on macOS/Linux
pip install -e ".[dev]"
pytest  # tests for the scorer and the questions, no API key needed
```

To run the real test you need both API keys as environment variables. Never paste them into a script or commit them.

```bash
export OPENAI_API_KEY=...
export ANTHROPIC_API_KEY=...
python -m datagovmy_bm_bench.runner
```

This makes 30 paid API calls (15 questions x 2 models). Results go to `benchmarks/results/<timestamp>.csv` and a summary prints on screen.

## How the scoring works

`markers.py` has 14 word pairs where Bahasa Malaysia and Bahasa Indonesia use different words for the same thing, for example `boleh`/`bisa`, `kerajaan`/`pemerintah`, `muat turun`/`unduh`, `laman web`/`situs web`, `percuma`/`gratis`, `maklumat`/`informasi` and `pautan`/`tautan`. I checked the Malaysian side against the `datagovmy-ai` docs, so it matches how the Malaysian government writes. Each answer gets a drift ratio, `bi_hits / (bm_hits + bi_hits)`, from simple whole-word matching that ignores capital letters.

This is a simple word count, not a language detector. I left out words that people use in both languages (`tapi`, `tak`) to avoid false hits. It only catches word choice, not grammar, spelling or tone. A test (`tests/test_queries.py`) checks that every question has at least one Malaysian word and no Indonesian ones, so the questions cannot push the result before the model answers.

Read the real answers in the CSV before trusting the ratio. A ratio of 0.5 from one word on each side is a weak signal. The same ratio from five words on each side is much stronger.

## Result so far

One run, 15 questions, both models: no Bahasa Indonesia words in any answer, from either model. GPT-4.1 used 83 Malaysian words in total and Claude used 63. Both stayed in good Bahasa Malaysia.

So the drift they described did not show up here. There are a few possible reasons. 15 questions and one run is small. The context is full of clean official Bahasa Malaysia docs, which may keep the model on track more than their real search results do. Their problem may also depend on an older prompt, a different temperature, or questions I did not try. This does not prove the problem is not real. It only means I did not catch it.

## Things to know

- Same prompt, same context and same questions for both models. GPT-4.1 runs at `temperature=0`, like `datagovmy-ai`. Claude does not, because current Claude 5 models refuse a `temperature` setting (the API returns a 400 error), so Claude runs at its default. This is a real difference between the two runs.
- `gpt-4.1` is the model `datagovmy-ai` uses today.
- I picked `claude-sonnet-5` as a similar tier to `gpt-4.1`. You can change it in one line in `providers.py`.
- It only tests the final answer. `datagovmy-ai` also uses `gpt-4.1-mini` to rewrite and expand the question. I did not test that, since their complaint is about the answer language.

## Limits

- 15 questions can show a pattern but is not enough for a proper study.
- The word list was made by hand for government and API docs. Other topics would need other words.
- It does not test their real search. I load a fixed set of `.mdx` files directly, so only the answer step is tested.
- The raw CSV files (`benchmarks/results/*.csv`) are gitignored. The full answer text matters more than any count, and a bare CSV loses the date, model version and cost that give a number meaning later.
