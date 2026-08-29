import json
import os
import time
from typing import List, Dict, Any
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from utils.logger import logger

class JobFamily(BaseModel):
    family_name: str
    match_percentage: int
    reason: str

class RankedJob(BaseModel):
    job_title: str
    company: str
    location: str
    match_score: int
    zero_score_reason: str         # NEW: Explains exactly why a job scored 0
    ats_score: int
    outreach_email_draft: str
    experience_required: str
    salary: str
    posted: str
    matched_skills: list[str]      # NEW: Explicitly list the skills you have that they want
    skill_gaps: list[str]          # NEW: Explicitly list the skills you are missing
    why_you_match: str
    potential_concerns: str
    application_url: str

class MasterEvaluationReport(BaseModel):
    candidate_summary: str
    recommended_job_families: list[JobFamily]
    search_queries: list[str]
    top_job_recommendations: list[RankedJob]
    skill_gap_analysis: str
    search_strategy: str

def score_and_rank_jobs(resume_text: str, user_prefs: str, scraped_jobs: List[Dict[str, Any]]) -> dict:
    logger.info("Initiating Master Job Matcher Agent...")
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

    jobs_text = ""
    for idx, job in enumerate(scraped_jobs[:15]): 
        jobs_text += f"\n--- Job {idx} ---\n"
        jobs_text += f"Title: {job.get('job_title')}\nCompany: {job.get('company')}\nLocation: {job.get('location')}\n"
        jobs_text += f"URL: {job.get('apply_link')}\nPosted: {job.get('posted_time')}\n"
        jobs_text += f"Desc: {job.get('description', '')[:500]}...\n"

    prompt = f"""
    You are an AI-powered Job Recommendation Agent.

    INPUTS:
    1. Candidate Resume: {resume_text}
    2. User Request: {user_prefs}
    3. Scraped Jobs: {jobs_text}

    RULES: 
    - CRITICAL LOCATION RULE: Check the job's location against the User's Request. 
      1. Exact City/State match = High location score.
      2. Same Country match = Moderate location score.
      3. Completely out of the requested Country = INSTANT 0 SCORE.
    - ZERO SCORE REASON: If a job scores 0 (due to location or extreme mismatch), set 'match_score' to 0 and provide the exact reason in 'zero_score_reason' (e.g., "Location is in USA, but requested India").
    - SKILLS: Extract both 'matched_skills' (skills the candidate has that the job needs) and 'skill_gaps' (skills the job needs but candidate lacks).
    - ATS & OUTREACH: Generate an ATS Score (0-100) and draft a concise, highly personalized outreach email to the hiring manager for every recommended job.
    - Output exactly the Top 10 best matching jobs using the JSON schema.
    """

    max_retries = 2
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=MasterEvaluationReport, 
                    temperature=0.1
                )
            )
            return json.loads(response.text)
            
        except Exception as e:
            error_msg = str(e).lower()
            if "perday" in error_msg or "daily" in error_msg:
                logger.error("CRITICAL: Daily API Quota Exhausted.")
                return None 
            elif "429" in error_msg or "resource_exhausted" in error_msg:
                if attempt < max_retries - 1:
                    logger.warning(f"Rate limit hit. Sleeping 15s (Attempt {attempt+1}/{max_retries})")
                    time.sleep(15)
                    continue
            logger.error(f"Agent processing failed: {e}")
            return None
            
    return None