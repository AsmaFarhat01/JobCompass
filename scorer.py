import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
import json
from state import AgentState
from utils import get_text

load_dotenv()
os.environ['GOOGLE_API_KEY'] = os.getenv('GOOGLE_API_KEY')

llm = ChatGoogleGenerativeAI(model = "gemini-3.5-flash-lite")

def run_scoring(state : AgentState, stage: str) -> dict:
    jd_analysis = state["jd_analysis"]
    if stage == "before":
        resume_content = state["resume_text"]
    else:
        resume_content = state["rewritten_resume"]
    response = llm.invoke(f"""
You are an experienced technical recruiter and ATS specialist with 10 years of experience placing candidates at top tech companies.

Analyze the following JD analysis and resume analysis. Generate three scores from 0-100:

1. ATS Score - How well does the resume match the keywords, skills, and requirements that automated ATS systems filter for?
2. Job Fit Score - How genuinely qualified is this candidate for this role? Consider experience, skills, and seniority match.
3. Recruiter Score - As a human recruiter, how impressed would you be seeing this resume against this JD? Consider presentation, relevance, and overall impression.

Be strict and realistic. A score of 80+ means strong match. Below 50 means significant gaps.

Return ONLY this JSON, no explanation:
{{
  "ats_score": <number 0-100>,
  "job_fit_score": <number 0-100>,
  "recruiter_score": <number 0-100>
}}

JD Analysis: {jd_analysis}
Resume Analysis: {resume_content}
""")

    text = get_text(response)
    text = text.replace("```json","").replace("```","").strip()
    parsed = json.loads(text)

    if stage == "before":

        return {
        "ats_score_before": parsed["ats_score"],
        "job_fit_score_before": parsed["job_fit_score"],
        "recruiter_score_before": parsed["recruiter_score"]
    }

    else:
        return {
            "ats_score_after": parsed["ats_score"],
            "job_fit_score_after": parsed["job_fit_score"],
            "recruiter_score_after": parsed["recruiter_score"]
        }

    # Two thin wrapper functions for LangGraph nodes


def score_before(state: AgentState):
    return run_scoring(state,"before")

def score_after(state: AgentState):
    return run_scoring(state, "after")