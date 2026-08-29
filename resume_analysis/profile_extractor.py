import json
from google import genai
from google.genai import types
from pydantic import BaseModel
from utils.logger import logger
from utils.config import GEMINI_API_KEY

# 1. Initialize the NEW GenAI Client
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# 2. Define the Strict Schema using Pydantic (The modern standard)
class CandidateProfile(BaseModel):
    name: str
    current_role: str
    current_company: str
    experience_years: int
    skills: list[str]
    education: list[str]
    certifications: list[str]
    projects: list[str]
    industries: list[str]

def get_empty_profile() -> dict:
    return {
        "name": "", "current_role": "", "current_company": "", 
        "experience_years": 0, "skills": [], "education": [], 
        "certifications": [], "projects": [], "industries": []
    }

def extract_profile(resume_text: str) -> dict:
    logger.info("Initiating strict schema profile extraction via modern GenAI SDK.")
    
    if not resume_text or len(resume_text.strip()) < 50:
        logger.warning("Resume text is too short or empty.")
        return get_empty_profile()

    if not client:
        logger.error("No Gemini API key found. Extraction failed.")
        return get_empty_profile()

    try:
        # 3. Call the API using the new generate_content syntax
        response = client.models.generate_content(
            model='gemini-3.5-flash', # <--- CHANGED BACK TO 3.5
            contents=f"Extract the following candidate profile information from this resume text. Estimate years of experience if not explicitly stated.\n\nResume Text:\n{resume_text}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=CandidateProfile,
                temperature=0.1, 
            )
        )
        
        # Parse the guaranteed JSON
        profile_data = json.loads(response.text)
        logger.info("Successfully extracted candidate profile using modern SDK.")
        return profile_data
            
    except Exception as e:
        logger.error(f"Error during profile extraction: {e}")
        
        # The Dead Letter Queue (DLQ)
        dlq_file = "failed_extractions_dlq.txt"
        try:
            with open(dlq_file, "a", encoding="utf-8") as f:
                f.write(f"\n--- EXTRACTION FAILED ---\nERROR: {str(e)}\n")
                f.write(f"RESUME TEXT:\n{resume_text}\n")
                f.write("-" * 40 + "\n")
            logger.info(f"Saved failed extraction to {dlq_file}")
        except Exception as dlq_error:
            logger.error(f"Failed to write to DLQ: {dlq_error}")
            
        return get_empty_profile()