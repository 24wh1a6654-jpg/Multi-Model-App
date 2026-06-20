"""
Shared engine: model list, pricing, and the ask() function.
Both main.py (terminal) and app.py (Streamlit) import from here.
"""

import time
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# ---------- configuration ----------

MODELS = [
    "openai/gpt-4o-mini",
    "anthropic/claude-haiku-4-5",
    "google/gemini-2.0-flash",
    "meta-llama/llama-3.1-8b-instruct",
]

# Price per million tokens (USD). Update from https://openrouter.ai/models as needed.
PRICES = {
    "openai/gpt-4o-mini":                 {"in": 0.15,  "out": 0.60},
    "anthropic/claude-haiku-4-5":         {"in": 0.80,  "out": 4.00},
    "google/gemini-2.0-flash":            {"in": 0.075, "out": 0.30},
    "meta-llama/llama-3.1-8b-instruct":   {"in": 0.055, "out": 0.055},
}

# ---------- client ----------

def _client() -> OpenAI:
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        raise EnvironmentError(
            "OPENROUTER_API_KEY not found. "
            "Add it to your .env file: OPENROUTER_API_KEY=sk-or-..."
        )
    return OpenAI(api_key=key, base_url="https://openrouter.ai/api/v1")


# ---------- core function ----------

def ask(question: str, model: str, timeout: int = 30) -> dict:
    """
    Send `question` to `model` via OpenRouter.

    Returns a dict with keys:
        model, answer, latency_s, in_tokens, out_tokens, cost_usd, error
    On failure, `error` is a non-empty string and the other fields are None.
    """
    result = {
        "model": model,
        "answer": None,
        "latency_s": None,
        "in_tokens": None,
        "out_tokens": None,
        "cost_usd": None,
        "error": None,
    }

    try:
        client = _client()
        t0 = time.perf_counter()
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            max_tokens=512,
            timeout=timeout,
        )
        latency = time.perf_counter() - t0

        usage = response.usage
        in_tok = usage.prompt_tokens if usage else 0
        out_tok = usage.completion_tokens if usage else 0

        price = PRICES.get(model, {"in": 0.0, "out": 0.0})
        cost = (in_tok * price["in"] + out_tok * price["out"]) / 1_000_000

        result.update(
            answer=response.choices[0].message.content,
            latency_s=latency,
            in_tokens=in_tok,
            out_tokens=out_tok,
            cost_usd=cost,
        )

    except Exception as exc:
        result["error"] = str(exc)

    return result
