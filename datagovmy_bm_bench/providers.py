"""Thin wrappers around the two chat completion APIs under test.

Both functions read their API key from the environment (OPENAI_API_KEY,
ANTHROPIC_API_KEY) via each SDK's own default behavior; neither key is
ever passed as a literal string, logged, or written to a result file.

Both check for their env var up front rather than relying on catching
whatever exception the SDK happens to raise when a key is missing:
openai.OpenAI() raises openai.OpenAIError at construction, but
anthropic.Anthropic() only fails once .messages.create() is actually
called, and raises a plain builtin TypeError when it does, not a typed
exception, which isn't safe to catch broadly (it would also swallow real
bugs). An upfront check is simpler and correct for both providers instead
of chasing each SDK's particular failure mode.
"""

from __future__ import annotations

import os


class MissingAPIKeyError(RuntimeError):
    """Raised when the relevant API key isn't set, or is set but gets
    rejected by the provider. Caught by runner.py and turned into a
    clear message instead of a raw SDK traceback."""


def call_openai(system_prompt: str, query: str, model: str = "gpt-4.1") -> str:
    """Call GPT via the same model and temperature datagovmy-ai's
    chain.py uses for its main answer-generation call, so this is an
    apples-to-apples comparison of their actual configuration, not a
    generic OpenAI-vs-Anthropic comparison."""
    if not os.environ.get("OPENAI_API_KEY"):
        raise MissingAPIKeyError("OPENAI_API_KEY is not set")

    try:
        import openai
        from openai import OpenAI
    except ImportError as e:
        raise RuntimeError("pip install openai") from e

    client = OpenAI()
    try:
        response = client.chat.completions.create(
            model=model,
            temperature=0,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query},
            ],
        )
    except openai.AuthenticationError as e:
        raise MissingAPIKeyError("OPENAI_API_KEY was rejected by the API") from e
    return response.choices[0].message.content or ""


def call_anthropic(system_prompt: str, query: str, model: str = "claude-sonnet-5") -> str:
    """Call Claude with the same system prompt.

    No temperature is set: current Claude 5-family models reject the
    parameter outright ("temperature is deprecated for this model"),
    confirmed empirically, not from documentation, since the API returned
    a 400 the first time this was tried with temperature=0. This means
    the two providers aren't sampled at identical settings; see README.md
    "Fairness notes" for why that's disclosed rather than papered over.
    """
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise MissingAPIKeyError("ANTHROPIC_API_KEY is not set")

    try:
        import anthropic
    except ImportError as e:
        raise RuntimeError("pip install anthropic") from e

    client = anthropic.Anthropic()
    try:
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": query}],
        )
    except anthropic.AuthenticationError as e:
        raise MissingAPIKeyError("ANTHROPIC_API_KEY was rejected by the API") from e
    return "".join(block.text for block in response.content if block.type == "text")
