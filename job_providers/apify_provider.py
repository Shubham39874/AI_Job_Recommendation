import subprocess
import json
import os
import glob
import shutil
from utils.logger import logger

def fetch_linkedin_jobs_via_apify(keyword: str, location: str, limit: int = 15):
    logger.info(f"Preparing local background scrape for '{keyword}' in '{location}'...")
    
    base_dir = os.getcwd()
    scraper_dir = os.path.join(base_dir, "job-scraper")
    storage_dir = os.path.join(scraper_dir, "storage")
    
    # FIX: Completely delete the storage folder to prevent old job caching
    if os.path.exists(storage_dir):
        shutil.rmtree(storage_dir)
        
    dataset_dir = os.path.join(storage_dir, "datasets", "default")
    keyvalue_dir = os.path.join(storage_dir, "key_value_stores", "default")
    os.makedirs(keyvalue_dir, exist_ok=True)
    
    input_file_path = os.path.join(keyvalue_dir, "INPUT.json")
    with open(input_file_path, "w") as f:
        json.dump({"keyword": keyword, "location": location, "limit": limit}, f)

    try:
        logger.info("Triggering local Apify scraper...")
        custom_env = os.environ.copy()
        subprocess.run(
            ["npx", "apify", "run"], 
            cwd=scraper_dir, check=True, shell=True,
            env=custom_env, capture_output=True 
        )
    except subprocess.CalledProcessError as e:
        logger.error(f"Local scraping failed: {e.stderr.decode('utf-8')}")
        return []

    jobs = []
    if os.path.exists(dataset_dir):
        for file_path in glob.glob(os.path.join(dataset_dir, "*.json")):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    jobs.append(json.load(f))
            except Exception as e:
                logger.error(f"Error reading job file: {e}")
    return jobs