# Multi-Model Comparison Tool

Ask one question to four LLMs via OpenRouter and compare answers, speed, and cost.

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your OpenRouter API key to .env
#    (edit the file — replace the placeholder with your real key)
#    OPENROUTER_API_KEY=sk-or-...
```

Get a free key at https://openrouter.ai

## Run (terminal)

```bash
python main.py
```

## Run (web UI)

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser.

## Project structure

```
.env                ← your API key (never committed)
.gitignore
spec.md             ← the specification written before any code
requirements.txt
llm.py              ← shared engine: models, prices, ask()
main.py             ← terminal entry point
app.py              ← Streamlit web interface
README.md
```
