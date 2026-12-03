import os
from dotenv import load_dotenv
import json
from state import AgentState
from langchain_google_genai import ChatGoogleGenerativeAI
from utils import get_text

load_dotenv()
os.environ['GOOGLE_API_KEY'] = os.getenv('GOOGLE_API_KEY')

llm = ChatGoogleGenerativeAI(model = "gemini-3.5-flash-lite")

def analyze(state: AgentState) -> AgentState:
    jd_text = state["jd_text"]
    resume_text = state["resume_text"]
    response = llm.invoke( f"""
       You are an expert job application analyzer.

Extract the following from the job description and resume provided.

From the JD, extract:
- job_title, seniority, years_experience_required, required_skills, 
  nice_to_have_skills, keywords, visa_mentions, location, company_name

Rule: for company_name, use the employer only if the job description clearly names it. If only a job board or no company appears, use null. Do not guess.  

From the resume, extract:
- current_title, seniority, years_experience, skills, certifications,
  education, projects, keywords, visa_status, location, portfolio

Return ONLY this JSON structure, no explanation:
{{
  "jd_analysis": {{...}},
  "resume_analysis": {{...}}
}}

JD: {jd_text}
RESUME: {resume_text} 

     """)
     

    text = get_text(response)
    text = text.replace("```json","").replace("```","").strip()
    parsed = json.loads(text)

    return {
        "jd_analysis": parsed["jd_analysis"],
        "resume_analysis":parsed["resume_analysis"]
    }

