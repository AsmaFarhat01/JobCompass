import os
from dotenv import load_dotenv
import json
from state import AgentState
from tavily import TavilyClient

load_dotenv()
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

def research(state: AgentState) -> AgentState:
    jd_analysis = state["jd_analysis"]
    job_title = jd_analysis["job_title"]
    company = state.get("company_override") or jd_analysis["company_name"]

    query = f"{company} {job_title} hiring manager OR recruiter OR talent acquisition"
    results = tavily.search(query=query,max_results = 3)

    return {
        "hiring_manager" : results["results"]
    }
