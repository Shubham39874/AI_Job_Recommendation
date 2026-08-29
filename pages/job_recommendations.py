import streamlit as st
from job_providers.apify_provider import fetch_linkedin_jobs_via_apify
from matching.job_matcher import score_and_rank_jobs

st.set_page_config(page_title="Job Recommendations", page_icon="🎯", layout="wide")

def main():
    st.title("🎯 Job Recommendations & Agent Analysis")
    
    if "resume_text" not in st.session_state or not st.session_state.resume_text:
        st.warning("Please go to the Home page and upload your PDF resume first.")
        st.stop()

    with st.form("job_search_form"):
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            search_keyword = st.text_input("Job Title / Keyword", value="Data Scientist")
        with col2:
            search_location = st.text_input("Location", value="Delhi NCR, India")
        with col3:
            limit = st.number_input("Max Jobs to Scrape", min_value=5, max_value=30, value=10)
            
        submit_search = st.form_submit_button("🚀 Run AI Scraper & Find Matches", type="primary", use_container_width=True)

    if submit_search:
        with st.spinner(f"Scraping jobs for '{search_keyword}' in '{search_location}'..."):
            raw_jobs = fetch_linkedin_jobs_via_apify(keyword=search_keyword, location=search_location, limit=limit)
            
            if not raw_jobs:
                st.error("No jobs found or scraper failed.")
                st.stop()
                
        with st.spinner("AI Agent is scoring and ranking jobs..."):
            # Automatically append the location to the user prefs to enforce strict location matching
            user_prefs = st.session_state.get("user_preferences", "")
            user_prefs += f"\nStrict Location Preference: {search_location}"
            
            report = score_and_rank_jobs(st.session_state.resume_text, user_prefs, raw_jobs)
            
            if report:
                st.session_state.master_report = report
                st.success("Analysis complete!")
            else:
                st.error("Failed to generate AI report.")
                st.stop()

    if "master_report" in st.session_state:
        report = st.session_state.master_report
        st.divider()
        
        st.header("🏆 Top Job Matches")
        top_jobs = report.get("top_job_recommendations", [])
            
        for idx, job in enumerate(top_jobs):
            match_score = job.get('match_score', 0)
            
            with st.container(border=True):
                st.subheader(f"#{idx+1} {job.get('job_title')} at {job.get('company')}")
                
                cols = st.columns(5)
                cols[0].metric("Match Score", f"{match_score}/100")
                cols[1].metric("ATS Score", f"{job.get('ats_score', 0)}/100")
                cols[2].write(f"📍 {job.get('location', 'Not specified')}")
                cols[3].write(f"💰 {job.get('salary', 'Not disclosed')}")
                cols[4].write(f"⏳ {job.get('experience_required', 'Not specified')}")
                
                # Handle Zero Score Rejections
                if match_score == 0:
                    st.error(f"**Rejected:** {job.get('zero_score_reason', 'Did not match constraints.')}")
                else:
                    st.success(f"**Why you match:** {job.get('why_you_match', '')}")
                    
                    # Side-by-side Skills Display
                    skill_cols = st.columns(2)
                    with skill_cols[0]:
                        matched = job.get('matched_skills', [])
                        if matched:
                            st.info(f"**✅ Matched Skills:** {', '.join(matched)}")
                    with skill_cols[1]:
                        gaps = job.get('skill_gaps', [])
                        if gaps:
                            st.warning(f"**❌ Skill Gaps:** {', '.join(gaps)}")
                    
                    with st.expander("✉️ View Outreach Email Draft"):
                        st.write(job.get('outreach_email_draft', 'No draft provided.'))
                        
                    if job.get('application_url'):
                        st.link_button("Apply Here", job.get('application_url'))

if __name__ == "__main__":
    main()