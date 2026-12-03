from typing import TypedDict
class AgentState(TypedDict):
    #raw inputs
    jd_text: str
    resume_text:str
    #analysis results
    jd_analysis: dict
    resume_analysis: dict
    # Before rewriting scores
    ats_score_before: int
    job_fit_score_before: int
    recruiter_score_before: int
    # After rewriting scores
    ats_score_after: int    
    job_fit_score_after: int
    recruiter_score_after: int
    #compass decision
    compass_direction: str
    #outputs
    rewritten_resume:str
    hiring_manager: list
    outreach_message: str
    recipient:dict
    company_override: str