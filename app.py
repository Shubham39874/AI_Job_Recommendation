import streamlit as st
import os
from utils.pdf_helper import extract_text_from_pdf

st.set_page_config(page_title="AI Job Platform", page_icon="💼", layout="wide")

def main():
    # --- 1. THE API KEY SIDEBAR ---
    with st.sidebar:
        st.header("🔑 API Configurations")
        st.markdown("Enter your keys to power the AI and Scraper.")
        
        gemini_key = st.text_input("Gemini API Key", type="password", placeholder="AIzaSy...")
        apify_key = st.text_input("Apify API Key", type="password", placeholder="apify_api_...")
        
        # Save keys to the environment so backend files can read them
        if gemini_key:
            os.environ["GEMINI_API_KEY"] = gemini_key
        if apify_key:
            os.environ["APIFY_TOKEN"] = apify_key
            
        if not gemini_key or not apify_key:
            st.warning("⚠️ Please provide both API keys to unlock full functionality.")

    # --- 2. MAIN APP CONTENT ---
    st.title("💼 AI Job Recommendation Platform")
    st.markdown("Upload your resume and let our AI Agent find, scrape, and rank the best jobs for you.")
    
    uploaded_file = st.file_uploader("📄 Upload your Resume (PDF)", type=["pdf"])
    
    user_preferences = st.text_area(
        "🎯 Any specific preferences? (Optional)", 
        placeholder="e.g., I am looking for Data Scientist roles in Delhi NCR paying ₹18–25 LPA."
    )
    
    # Disable the button if keys are missing
    app_ready = bool(gemini_key and apify_key)
    
    if st.button("🚀 Analyze Profile & Save", type="primary", use_container_width=True, disabled=not app_ready):
        if uploaded_file is not None:
            with st.spinner("Extracting text from PDF in memory..."):
                resume_text = extract_text_from_pdf(uploaded_file.read())
                
                if not resume_text.strip():
                    st.error("Could not read text from this PDF. It might be an image-based PDF or scanned document.")
                    st.stop()
                    
                st.session_state.resume_text = resume_text
                st.session_state.user_preferences = user_preferences
                st.success("✅ Resume parsed! You can now navigate to 'Job Recommendations' in the sidebar.")
        else:
            st.warning("Please upload a PDF resume first.")

if __name__ == "__main__":
    main()