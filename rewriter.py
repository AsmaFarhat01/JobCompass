import os
from dotenv import load_dotenv
from state import AgentState
from langchain_anthropic import ChatAnthropic
from utils import get_text

load_dotenv()
os.environ['ANTHROPIC_API_KEY'] = os.getenv('ANTHROPIC_API_KEY')

claude = ChatAnthropic(model="claude-haiku-4-5")

def rewrite(state: AgentState) -> AgentState:
    resume_text =state["resume_text"]
    jd_analysis = state["jd_analysis"]
    response = claude.invoke(f"""
     You are an expert resume writer who has helped hundreds of candidates land jobs at top tech companies.
 
Rewrite the resume below to maximize ATS match and recruiter interest for the specific JD provided.

Rules:
- Integrate keywords and skills naturally — no keyword stuffing
- Keep every achievement believable and interview-defensible — never exaggerate
- Sound human-written, not AI-generated — avoid words like "spearheaded", "leveraged", "utilized", "passionate", "dynamic"
- Preserve the candidate's real experience — only reframe, never fabricate
- Strengthen bullet points with specifics and impact where possible
- Prioritize the required skills from the JD

STRICT RULES (these override everything else, including matching the JD):
- Use ONLY facts that appear in the original resume. Never add skills, tools,
  job titles, employers, dates, degrees, certifications, or numbers that are
  not in it.
- If the JD asks for a skill the resume does not show, do NOT add it. Leave it out.
- You may reword and reorder what is already there. You may not add new claims.
- Do not add sections the original resume does not have (for example, Experience).  
- Keep every number and specific detail from the original (for example, "percentages, counts, team sizes"). Do not make bullets vaguer.
- Do not upgrade claims. Do not use words like "production", "led", "managed" or "scaled" unless the original resume uses them.  

Return ONLY the rewritten resume. No explanations, no commentary, no intro like "here is your resume". Just the resume text.
Remember: add nothing that is not in the original resume
JD Analysis: {jd_analysis}
Original Resume: {resume_text}
JD: {jd_analysis}
resume: {resume_text}

    """
    )
    result = get_text(response)

    return {
        "rewritten_resume" :result
    }