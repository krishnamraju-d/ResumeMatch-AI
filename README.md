# ResumeMatch AI

**An AI resume tailor that rewrites your resume for a specific job — without inventing anything.**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=google&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black)

<!-- Add a screenshot: upload an image to the repo, then uncomment the next line -->
<!-- ![ResumeMatch AI screenshot](screenshot.png) -->

Tailors your resume to a specific job description - for **any field**
(data, software, healthcare, finance, marketing, education, operations...).
It rebuilds the resume instead of swapping one word:

| Part of resume | What happens |
|---|---|
| Professional summary | Written fresh for the target role |
| Experience bullets | Every bullet rewritten in the job's language, re-ordered by relevance, overlaps merged |
| Projects | Ranked by relevance; full re-targeting mode trims ones that don't help |
| Skills | Regrouped into categories that fit the job, job's must-haves first, job's spelling |

## How it stays honest

The AI is told the rules, **and code checks every line afterwards**:

- No number can appear unless it was already in that bullet.
- No tool, software, license or certification can be added unless it is
  already in that part of your resume, or you ticked it as a skill you have.
- General skills (e.g. "data visualization", "communication") may be named
  only when a specific bullet of yours proves it. These are listed for you to review.
- A line that fails is sent back to the AI once to fix; if it still fails,
  your original line is kept.

## Tailoring strength

- **Light polish** - same bullets, sharper wording, job terminology.
- **Balanced rewrite** (default) - every bullet rewritten and re-ordered.
- **Full re-targeting** - reframes everything toward the role and trims
  what doesn't help. Good for career changes.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (source .venv/bin/activate on Mac/Linux)
pip install -r requirements.txt
copy .env.example .env          # then put your key in .env
streamlit run app.py
```

Use `AI_PROVIDER=gemini` for the best rewrites. `ollama` works offline but
an 8B model writes noticeably weaker bullets. With no AI reachable the app
still runs with rule-based tailoring (new summary, re-ordered bullets,
projects and skills).

## How it works

```
job description ──> jd_profile.py   title, industry, must-haves, key phrases (any field)
resume text     ──> resume_model.py sections -> entries -> bullets
                    tailor.py       evidence -> rewrite each entry -> check -> repair/fallback
                                    -> skills -> summary
                    ats_scorer.py   weighted score from the job's own keywords
                    fact_validator  whole-resume safety check
```

## Evaluation

```bash
python tools/evaluate.py
```

Runs the resume against 4 job types (healthcare data analyst, ML engineer,
marketing analyst, registered nurse) at all 3 strengths and writes
`outputs/evaluation.md`: ATS before/after, % of bullets rewritten, unsafe
rewrites blocked, and "trap" skills leaked (the goal is 0).
`outputs/evaluation_examples.md` has before/after pairs.

## Tests

```bash
python -m pytest tests -q
```

The tests use a fake AI that deliberately tries to invent a tool and a
number, to prove the checks catch it.

## Author

**V J Krishnam Raju Danthuluri** — M.S. Data Science, UMBC
[GitHub](https://github.com/krishnamraju-d) · [LinkedIn](https://linkedin.com/in/krishnamraju-danthuluri)
