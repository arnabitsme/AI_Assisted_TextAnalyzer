# WindNCR Quality System

A Python-based AI application that analyzes **Non-Conformance Report (NCR)** descriptions using the **5W1H framework** (What, Where, When, Who, Why, How), purpose-built for **wind power manufacturing** operations.

Powered by **Claude Opus 4.6** (Anthropic) with adaptive thinking for deep, industry-specific analysis.

---

## Features

- **5W1H Extraction** — Identifies and evaluates each element from free-text NCR descriptions
- **Accuracy Score** — 0–100 score based on presence and quality of all six elements
- **Completeness Rating** — Excellent / Good / Fair / Poor classification
- **Clarity Evaluation** — Narrative assessment of the NCR's usefulness for root cause analysis
- **Improvement Suggestions** — 3–5 specific, actionable recommendations
- **Suggested Rewrite** — A fully rewritten example NCR with all 5W1H elements included
- **Wind Power Context** — Analysis grounded in IEC 61400, DNV-ST-0376, ISO 9001, 8D/CAPA terminology

---

## Interfaces

### Web UI (Streamlit) — `app.py`
A browser-based interface with login, dark wind-power theme, and rich results display.

### CLI Tool — `ncr_analyzer.py`
A terminal application using `rich` for formatted output. Supports multi-line input and multiple analyses per session.

---

## Project Structure

```
Text Analyzer/
├── app.py              # Streamlit web UI
├── ncr_analyzer.py     # CLI application
├── requirements.txt    # Python dependencies
├── .streamlit/
│   └── config.toml     # Streamlit dark theme configuration
└── README.md
```

---

## Prerequisites

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com) (starts with `sk-ant-...`)

---

## Installation

```bash
cd "c:/My AI apps/Text Analyzer"
pip install -r requirements.txt
```

**Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `anthropic` | ≥0.40.0 | Claude API client |
| `pydantic` | ≥2.0.0 | Structured output validation |
| `streamlit` | ≥1.35.0 | Web UI framework |
| `rich` | ≥13.0.0 | CLI formatting |

---

## Usage

### Web UI

**PowerShell:**
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
$env:PYTHONUTF8 = "1"
streamlit run app.py
```

**Command Prompt:**
```cmd
set ANTHROPIC_API_KEY=sk-ant-...
set PYTHONUTF8=1
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

#### Demo Accounts

| Name | Username | Password | Role |
|------|----------|----------|------|
| John Doe | `john.doe` | `JohnDoe@wind1` | QA Engineer |
| Demo User | `demo` | `Demo@1234` | Guest |
| Admin | `admin` | `Admin@wind1` | Administrator |

Click **"Use John Doe's account →"** on the login page for instant one-click access.

---

### CLI

**PowerShell:**
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
$env:PYTHONUTF8 = "1"
python ncr_analyzer.py
```

Paste your NCR text at the prompt and press **Enter twice** to submit. Type `quit` to exit.

---

## 5W1H Scoring

Each of the six elements contributes up to ~17 points toward the accuracy score:

| Quality | Points | Description |
|---------|--------|-------------|
| **Strong** | Full | Specific, detailed, and actionable |
| **Adequate** | Half | Mentioned but vague or incomplete |
| **Weak / Absent** | 0 | Missing or insufficient |

| Score Range | Completeness Rating |
|-------------|---------------------|
| 80–100 | Excellent |
| 60–79 | Good |
| 40–59 | Fair |
| 0–39 | Poor |

---

## Example NCR

**Input:**
> Blade serial B-2024-0312 failed ultrasonic NDT during post-cure inspection. Delamination found in spar cap at station 18m from root, approximately 200mm × 80mm. Detected by UT technician on second shift. Likely caused by insufficient vacuum pressure during infusion.

**Output highlights:**
- WHAT: Strong — component, defect type, dimensions, location on blade
- WHERE: Adequate — blade location specified, but no facility or mold ID
- WHEN: Adequate — shift identified, no date
- WHO: Adequate — technician role only, no name or infusion operator
- WHY: Adequate — plausible root cause but stated as speculative
- HOW: Strong — UT method clearly identified
- **Score: 65/100 — Good**

---

## Notes

- The API key is never stored; it is read from the `ANTHROPIC_API_KEY` environment variable at runtime.
- `PYTHONUTF8=1` is required on Windows to correctly render Unicode characters in the terminal and Streamlit.
- Each analysis uses Claude Opus 4.6 with adaptive thinking — response time is typically 10–30 seconds depending on NCR complexity.
