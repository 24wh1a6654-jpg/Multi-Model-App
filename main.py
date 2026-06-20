"""
Multi-Model Comparison Tool — terminal entry point.
Run:  python main.py
"""

from llm import ask, MODELS

# ---------- output formatting ----------

COL_W = 28  # width of each model column


def _preview(text: str, width: int = COL_W) -> str:
    """Truncate text to fit a column, appending … if cut."""
    if len(text) <= width:
        return text
    return text[: width - 1] + "…"


def print_results(results: list[dict]) -> None:
    """Print four model results as aligned side-by-side columns."""
    sep = "─" * COL_W

    # Header row
    headers = [r["model"].split("/")[-1][:COL_W] for r in results]
    print("\n" + "  ".join(f"{h:<{COL_W}}" for h in headers))
    print("  ".join(sep for _ in results))

    # Answer preview (up to 6 lines of wrapped text per column)
    max_lines = 6
    answer_lines: list[list[str]] = []
    for r in results:
        if r["error"]:
            raw = f"ERROR: {r['error']}"
        else:
            raw = r["answer"] or ""
        # wrap naively at COL_W characters
        wrapped = []
        for i in range(0, max(len(raw), 1), COL_W):
            wrapped.append(raw[i : i + COL_W])
        answer_lines.append(wrapped[:max_lines])

    for row_idx in range(max_lines):
        cells = []
        for col in answer_lines:
            cell = col[row_idx] if row_idx < len(col) else ""
            cells.append(f"{cell:<{COL_W}}")
        print("  ".join(cells))

    print("  ".join(sep for _ in results))

    # Metrics row
    metrics = []
    for r in results:
        if r["error"]:
            metrics.append(f"{'(failed)':<{COL_W}}")
        else:
            line = f"{r['latency_s']:.2f}s  ${r['cost_usd']:.6f}"
            metrics.append(f"{line:<{COL_W}}")
    print("  ".join(metrics))
    print()


# ---------- main ----------

def main() -> None:
    question = input("Question: ").strip()
    if not question:
        print("No question entered — exiting.")
        return

    print(f"\nAsking {len(MODELS)} models …\n")

    results = []
    for model in MODELS:
        print(f"  • {model} …", end=" ", flush=True)
        r = ask(question, model)
        if r["error"]:
            print(f"ERROR — {r['error'][:60]}")
        else:
            print(f"done ({r['latency_s']:.2f}s)")
        results.append(r)

    print_results(results)


if __name__ == "__main__":
    main()
