"""
Multi-Model Comparison Tool — Streamlit web interface.
Run:  streamlit run app.py
"""

import streamlit as st
from llm import ask, MODELS

# ---------- page config ----------

st.set_page_config(
    page_title="Multi-Model Comparison Tool",
    page_icon="🤖",
    layout="wide",
)

# ---------- custom CSS ----------

st.markdown("""
<style>
/* Gradient hero banner */
.hero {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 40%, #f64f59 100%);
    border-radius: 16px;
    padding: 2.5rem 2rem 2rem 2rem;
    margin-bottom: 1.8rem;
    text-align: center;
    box-shadow: 0 8px 32px rgba(102,126,234,0.3);
}
.hero h1 {
    color: white;
    font-size: 2.4rem;
    font-weight: 800;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.5px;
}
.hero p {
    color: rgba(255,255,255,0.88);
    font-size: 1.05rem;
    margin: 0;
}

/* Model cards */
.model-card {
    border-radius: 14px;
    padding: 1.4rem 1.2rem 1rem 1.2rem;
    margin-bottom: 0.5rem;
    border: 1.5px solid transparent;
    box-shadow: 0 4px 18px rgba(0,0,0,0.08);
    min-height: 220px;
}
.card-gpt      { background: linear-gradient(145deg,#e0f7fa,#b2ebf2); border-color:#00acc1; }
.card-claude   { background: linear-gradient(145deg,#f3e5f5,#e1bee7); border-color:#8e24aa; }
.card-gemini   { background: linear-gradient(145deg,#fff8e1,#ffecb3); border-color:#f9a825; }
.card-llama    { background: linear-gradient(145deg,#e8f5e9,#c8e6c9); border-color:#388e3c; }
.card-error    { background: linear-gradient(145deg,#fce4ec,#f8bbd0); border-color:#c62828; }

.card-title {
    font-size: 1.1rem;
    font-weight: 700;
    margin-bottom: 0.1rem;
}
.card-subtitle {
    font-size: 0.72rem;
    color: #555;
    margin-bottom: 0.8rem;
}
.card-answer {
    font-size: 0.9rem;
    line-height: 1.6;
    color: #222;
    margin-bottom: 1rem;
}
.card-error-text {
    font-size: 0.85rem;
    color: #b71c1c;
    font-style: italic;
}

/* Metric pill row */
.metrics-row {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-top: 0.6rem;
}
.metric-pill {
    border-radius: 20px;
    padding: 0.25rem 0.75rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: white;
}
.pill-speed  { background: #1565c0; }
.pill-cost   { background: #2e7d32; }
.pill-tokens { background: #6a1b9a; }

/* Section label */
.section-label {
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #888;
    margin-bottom: 0.3rem;
}

/* Divider */
hr.fancy { border: none; border-top: 2px dashed #ddd; margin: 1.2rem 0; }
</style>
""", unsafe_allow_html=True)

# ---------- hero banner ----------

st.markdown("""
<div class="hero">
  <h1>🤖 Multi-Model Comparison Tool</h1>
  <p>Ask one question · watch four AIs answer · pick the best one for your task</p>
</div>
""", unsafe_allow_html=True)

# ---------- model colour map ----------

CARD_CLASSES = {
    "openai/gpt-4o-mini":               ("card-gpt",    "🟦", "GPT-4o Mini"),
    "anthropic/claude-haiku-4-5":        ("card-claude", "🟣", "Claude Haiku"),
    "google/gemini-2.0-flash":           ("card-gemini", "🟡", "Gemini 2.0 Flash"),
    "meta-llama/llama-3.1-8b-instruct":  ("card-llama",  "🟢", "Llama 3.1 8B"),
}

def card_class(model: str) -> tuple:
    return CARD_CLASSES.get(model, ("card-gpt", "🔵", model.split("/")[-1]))

# ---------- input area ----------

st.markdown('<div class="section-label">Your Question</div>', unsafe_allow_html=True)
question = st.text_area(
    "",
    placeholder="e.g.  Explain quantum entanglement in one paragraph.",
    height=110,
    label_visibility="collapsed",
)

st.markdown('<div class="section-label" style="margin-top:1rem">Models to Compare</div>', unsafe_allow_html=True)
selected_models = st.multiselect(
    "",
    options=MODELS,
    default=MODELS,
    format_func=lambda m: f"{card_class(m)[1]}  {card_class(m)[2]}",
    label_visibility="collapsed",
)

col_btn, col_note = st.columns([1, 4])
with col_btn:
    compare_clicked = st.button(
        "⚡ Compare Models",
        disabled=bool(st.session_state.get("running", False)),
        type="primary",
        use_container_width=True,
    )
with col_note:
    st.caption("💡 Prices are illustrative estimates — check openrouter.ai/models for live rates.")

# ---------- run comparison ----------

if compare_clicked:
    if not question.strip():
        st.warning("✏️ Please enter a question before comparing.")
    elif not selected_models:
        st.warning("☑️ Select at least one model.")
    else:
        st.session_state["running"] = True
        results = []

        progress = st.progress(0, text="Starting…")
        total = len(selected_models)

        for i, model in enumerate(selected_models):
            _, emoji, label = card_class(model)
            progress.progress((i) / total, text=f"Asking {emoji} {label}…")
            r = ask(question.strip(), model)
            results.append(r)

        progress.progress(1.0, text="Done!")
        st.session_state["running"] = False

        st.markdown('<hr class="fancy">', unsafe_allow_html=True)
        st.markdown(
            f'<div class="section-label">Results — {total} model{"s" if total>1 else ""}</div>',
            unsafe_allow_html=True,
        )

        cols = st.columns(len(results))

        for col, r in zip(cols, results):
            css_class, emoji, label = card_class(r["model"])

            with col:
                if r["error"]:
                    st.markdown(f"""
                    <div class="model-card card-error">
                        <div class="card-title">❌ {label}</div>
                        <div class="card-subtitle">{r['model']}</div>
                        <div class="card-error-text">{r['error'][:300]}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    answer_preview = r["answer"] or ""
                    # escape HTML special chars
                    answer_preview = (
                        answer_preview
                        .replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;")
                    )

                    st.markdown(f"""
                    <div class="model-card {css_class}">
                        <div class="card-title">{emoji} {label}</div>
                        <div class="card-subtitle">{r['model']}</div>
                        <div class="card-answer">{answer_preview}</div>
                        <div class="metrics-row">
                            <span class="metric-pill pill-speed">⏱ {r['latency_s']:.2f}s</span>
                            <span class="metric-pill pill-cost">💰 ${r['cost_usd']:.6f}</span>
                            <span class="metric-pill pill-tokens">🔢 {r['in_tokens']:,} → {r['out_tokens']:,} tok</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
