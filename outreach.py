import os
import json
from dotenv import load_dotenv
from state import AgentState
from langchain_anthropic import ChatAnthropic
from utils import get_text

load_dotenv()
os.environ['ANTHROPIC_API_KEY'] = os.getenv('ANTHROPIC_API_KEY')

claude = ChatAnthropic(model="claude-haiku-4-5")

def generate_outreach(state: AgentState) -> AgentState:
    rewritten_resume= state["rewritten_resume"]
    jd_analysis = state["jd_analysis"]
    hiring_manager = state["hiring_manager"]
    response = claude.invoke(f"""
    You are an expert career coach who writes outreach messages that hiring managers actually respond to.

A job seeker has applied to a role and wants to send a personalized outreach message to the right person at the company.

Write a short, confident LinkedIn message or email that:
- Is 3-4 sentences maximum — short enough to read in 10 seconds
- - For the company, you may use only the company name and job title from JD Analysis. Do not describe what the company does or builds.
- Mentions one strong, relevant achievement from the resume that directly matches the JD
- Ends with a simple, low-pressure ask
- Sounds like a real human wrote it — no buzzwords, no desperation, no "I am passionate about..."

STRICT FACTUALITY RULES (these override all other instructions):
- Use ONLY facts explicitly stated in Rewritten Resume.
- Do not invent, infer, or embellish any employer, title, achievement, metric, skill, tool, company, date, certification, education detail, or person.
- Do not add any claim that is not present verbatim or directly supported by Rewritten Resume.
- If you cannot verify a detail from Rewritten Resume, omit it rather than guessing.
- You may rephrase and combine only the facts that are already present.

JD Analysis: {jd_analysis}
Rewritten Resume: {rewritten_resume}
Hiring Manager Search Results: {hiring_manager}

Pick one real person only if their name and role at the company appear in the search results. Never invent a name, role, or URL.

Return ONLY this JSON, no explanation:
{{
  "recipient_name": "<name of one real person from the search results, or null>",
  "recipient_role": "<that person's role at the company as stated in the search results, or null>",
  "source_url": "<the exact url of the search result that mentions that person, or null>",
  "message": "<the outreach message>"
}}

If no real person is found, use null for recipient_name, recipient_role, and source_url, and start the message with "Hi there,".
If a real person's name is found, start the message with "Hi <first name>,".
Do not include a subject line or any text outside the JSON.

    """
    )
    result = get_text(response).replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(result)
        recipient_name = parsed.get("recipient_name")
        recipient_role = parsed.get("recipient_role")
        source_url = parsed.get("source_url")
        message = parsed.get("message")

        result_urls = [item.get("url") for item in hiring_manager]
        if source_url not in result_urls:
            recipient_name = None
            recipient_role = None
            source_url = None
    except (json.JSONDecodeError, AttributeError, TypeError):
        message = result
        recipient_name = None
        recipient_role = None
        source_url = None

    return {
        "outreach_message": message,
        "recipient": {
            "name": recipient_name,
            "role": recipient_role,
            "source_url": source_url,
        }
    }