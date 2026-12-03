# 🧭 JobCompass

🔗 **[Live Demo](https://jobcompass-t5qk.onrender.com)** (free hosting, so the first load can take about a minute)

An AI agent that helps you decide **whether a job is worth applying to**, rewrites your resume for it **without inventing anything**, and drafts a short outreach message.

Paste or upload a job description and your resume. JobCompass scores the match, rewrites the resume, scores it again, and lets you confirm the employer before it looks for a contact and drafts a message.

---

## What It Does

1. **Analyzes** the job description and the resume (skills, seniority, location, employer)
2. **Scores** the resume before rewriting: ATS match, job fit, recruiter impression
3. **Rewrites** the resume for the role, using only facts already in the original
4. **Scores again** on the rewritten resume, so you can see the change
5. **Shows a compass verdict**: is the match strong enough to go for it?
6. **Asks you to confirm the employer**, because job posts often name a job board instead of the company
7. **Searches for a contact** (best effort) and **drafts a short outreach message** grounded in your resume

---

## How It Works

The agent is built with **LangGraph** and runs in two phases, with a human check in between.

```
Phase 1:  analyze → score (before) → rewrite → score (after)
                         ↓
          You review the scores and confirm the employer
                         ↓
Phase 2:  research (contact search) → generate outreach
```

State is shared between steps through a typed `AgentState`. Each step reads what it needs and returns only what it changes.

---

## Design Decisions

**Facts only.** The rewriter and the outreach writer are told to use only facts from the original resume: no new skills, tools, titles, employers or numbers, and no upgraded claims such as "production" or "led" unless the original says so.

**A prompt asks, code and people check.** Prompt rules reduce mistakes but cannot guarantee anything. So the design adds checks outside the model:
- The employer is never guessed. If the posting doesn't clearly name one, the model returns `null`, and the user confirms the company in the app.
- Input validation runs before any API call, and an all-zero score is shown as an error, not as a result (no silent failures).
- Model calls are retried once after a short pause, and failures show a friendly message with the technical details tucked away.

**Hybrid models.** Gemini handles analysis and scoring, Claude Haiku handles rewriting and outreach, and Tavily handles web search.

---

## Tech Stack

| Layer | Tool |
|-------|------|
| Agent orchestration | LangGraph |
| Analysis and scoring | Google Gemini |
| Rewriting and outreach | Anthropic Claude (Haiku) |
| Web search | Tavily |
| UI | Streamlit |
| File reading | pypdf, python-docx |
| Language | Python |

---

## Run Locally

```bash
git clone https://github.com/AsmaFarhat01/jobcompass
cd jobcompass
pip install -r requirements.txt
```

Create a `.env` file:

```
GOOGLE_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
TAVILY_API_KEY=your_key_here
```

Start the app:

```bash
python -m streamlit run app.py
```

---

## Known Limitations

- **Scores are not deterministic.** The same input can score a few points differently between runs, because the scoring is done by an LLM. Treat scores as a rough signal, not a measurement.
- **Contact search is best-effort.** Web search does not reliably return the right recruiter. When no LinkedIn profile is found, the app offers a LinkedIn search link instead.

---

## Project Structure

```
jobcompass/
├── state.py        # Shared AgentState (the data every step passes along)
├── graph.py        # The two LangGraph phases
├── analyzer.py     # Extracts structure from the JD and the resume
├── scorer.py       # ATS / job fit / recruiter scores
├── rewriter.py     # Facts-only resume rewrite
├── researcher.py   # Contact search
├── outreach.py     # Outreach message draft
├── utils.py        # Small shared helpers
├── app.py          # Streamlit UI
└── test_run.py     # Command-line test run
```