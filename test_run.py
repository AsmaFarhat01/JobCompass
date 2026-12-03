from graph import phase1_app, phase2_app

jd_text = """
Job Description:
company:DigitalHire

role:Generative AI Engineer, Entry Level (LLMs)
Position Overview
We are looking for a Generative AI Engineer to help build applications powered by large language models (LLMs). You will help create prompt workflows, retrieval-augmented generation (RAG) pipelines, and AI features that deliver business value safely and reliably.

Key Responsibilities
Build GenAI prototypes and production features using LLM APIs and open-source models
Develop prompt strategies and evaluate outputs for quality and consistency
Implement RAG using vector databases and document pipelines
Create automated tests and evaluation approaches for GenAI responses
Work on responsible AI practices (privacy, safety, bias mitigation)
Required Qualifications
Strong Python skills and comfort with APIs
Understanding of NLP fundamentals and basic ML concepts
Ability to write clean code and iterate quickly
Preferred Qualifications
Familiarity with LangChain or LlamaIndex (or similar orchestration tools)
Experience with vector databases (Pinecone, Weaviate, FAISS, Chroma)
Basic knowledge of embeddings, token limits, context windows, and prompt injection risks
Cloud and Docker exposure
"""

resume_text = """
Asma Farhat
AI Developer | Python, LLMs, RAG, LangChain, Docker
LinkedIn: www.linkedin.com/in/asmafarhat | GitHub: github.com/AsmaFarhat01
Work authorization: F-1 STEM OPT

PROJECTS

Simplified Docs - Legal Document Analyzer (Python, LangChain, Gemini, ChromaDB, Streamlit)
- Built a RAG pipeline that chunks, embeds and stores legal PDFs in ChromaDB so answers are grounded in the uploaded document.
- Added an evaluation layer that auto-generates Q&A pairs and scores answer quality with cosine similarity.
- Deployed on Streamlit Cloud as a live legal assistant.

Self-Healing Test Writer (Python, Gemini API, Pytest, Streamlit, Docker)
- Built an agentic retry loop that generates unit tests, runs them with pytest, and feeds errors back to the LLM for up to 3 fixes.
- Designed a scoring system based on pass/fail, retries and execution time.
- Containerized with Docker and deployed on Render.

SKILLS
Python, Google Gemini API, LangChain, LangGraph, ChromaDB, Pytest, Streamlit, Docker, Git, Regex, Prompt Engineering

EDUCATION
master of science in computer science [mar 2023-dec 2024
concordia university wisconsin
"""

phase1_result = phase1_app.invoke({
    "jd_text": jd_text,
    "resume_text": resume_text,
})

print("\n--- BEFORE REWRITING ---")
print("ATS:", phase1_result["ats_score_before"])
print("Job fit:", phase1_result["job_fit_score_before"])
print("Recruiter:", phase1_result["recruiter_score_before"])

print("\n--- AFTER REWRITING ---")
print("ATS:", phase1_result["ats_score_after"])
print("Job fit:", phase1_result["job_fit_score_after"])
print("Recruiter:", phase1_result["recruiter_score_after"])

result = phase2_app.invoke(phase1_result)

print("\n--- HIRING MANAGER SEARCH ---")
print(result.get("hiring_manager", "Skipped"))

print("\n--- OUTREACH MESSAGE ---")
print(result.get("outreach_message", "Skipped (score too low)"))
print("\n--- REWRITTEN RESUME ---")
print(result["rewritten_resume"])
print("\n--- JD ANALYSIS ---")
print(result["jd_analysis"]["company_name"])