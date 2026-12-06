# Meeting Summary

An LLM-powered meeting analysis application that transforms unstructured transcripts into structured summaries, decisions, and action items.

*Part of [Workshop](https://github.com/kyraofx/workshop) — a collection of hands-on technical learning projects.*

**Category:** LLM Engineering  
**Learning Focus:** Structured Outputs, LLM Performance & Evaluation  
**Created:** December 2026  
**Version:** 1.0  
**Status:** Completed  
**Availability:** Local Only

## Overview

Meeting Summary was created to explore end-to-end LLM application development, including prompt engineering, structured outputs, data validation, resource management, and evaluation.

The application allows users to analyze meeting transcripts, customize summaries, export structured results, and monitor technical performance.

## Features

- Transcript input through pasted text, TXT/Markdown uploads, or sample meetings
- Customizable target audience and summary length
- Extraction of participants, decisions, action items, deadlines, and risks
- Dynamic prompt construction
- Structured outputs using JSON Schema and Pydantic
- Preflight context and estimated cost validation
- Token usage, latency, cost, and throughput monitoring
- Markdown, JSON, and CSV exports
- API error handling and automated software testing

## Technologies

- Python
- Streamlit
- OpenAI SDK
- OpenRouter API
- Qwen3-30B-A3B-Instruct-2507
- Pydantic
- pytest
- JSON Schema

## How It Works

1. The user submits a meeting transcript and selects analysis preferences.
2. The application constructs instructions and generates a JSON Schema.
3. Token consumption and estimated request cost are checked against configured limits.
4. The transcript is submitted to the LLM through OpenRouter.
5. Pydantic validates the structured response.
6. The application calculates technical performance metrics.
7. The analysis is displayed and made available for download.

## Project Structure

- `app.py` — Streamlit user interface
- `analyzer.py` — LLM integration and processing orchestration
- `config.py` — Application settings and resource limits
- `models.py` — Data models and validation schemas
- `prompts.py` — Dynamic prompt construction
- `metrics.py` — Token, cost, and performance calculations
- `exporters.py` — Markdown, JSON, and CSV exports
- `samples/` — Synthetic meeting transcripts
- `tests/` — Automated software tests
- `requirements.txt` — Project dependencies
- `.env.example` — Environment configuration template
- `.gitignore` — Excluded local and sensitive files

## How to Run

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file containing your OpenRouter API key:

```env
OPENROUTER_API_KEY=your_api_key
```

Run the application:

```bash
streamlit run app.py
```

Run automated tests:

```bash
python3 -m pytest tests/ -v
```

## Testing & Results

### Software Testing

| Component | Tests Passed |
|---|---:|
| Data models | 5/5 |
| Technical metrics | 12/12 |
| Analysis engine | 9/9 |
| Export functionality | 5/5 |
| **Total** | **31/31** |

### LLM Evaluation

| Evaluation Metric | Result |
|---|---:|
| Meetings evaluated | 4 |
| Participant identification | 20/20 |
| Action item extraction | 16/16 |
| Owner accuracy | 100% |
| Deadline accuracy | 100% |

All software tests passed locally. LLM evaluation was conducted manually using synthetic meeting transcripts across development versions. One additional meeting was excluded due to an incorrect input submission.

These preliminary results are not representative of general model accuracy.

## Limitations

- AI-generated information requires human review.
- Token and API cost estimates are approximate.
- Schema validation does not guarantee factual accuracy.
- Additional security and usage controls are required for production deployment.

---

### About Workshop

Workshop is my personal collection of small technical projects created to explore technologies through hands-on learning and experimentation.

Projects are intentionally limited in scope. They may be deployed, run locally, remain experimental, or be unfinished. They are not intended for production use or active maintenance.