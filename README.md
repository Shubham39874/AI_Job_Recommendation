AI Job Recommendation & Search Agent
This is an automated job search and recommendation platform built with Python and Streamlit. It parses your PDF resume, scrapes live LinkedIn jobs, and leverages a Google Gemini AI Agent to semantically score matches, identify skill gaps, and draft personalized outreach emails.

Prerequisites
Python 3.9 or higher installed on your system.

Node.js installed (required to run the Apify web scraper locally).

Apify Integration Details
Local Execution: The scraper runs locally via the npx apify run command inside the job-scraper/ directory. It does not require a paid Apify cloud subscription.

Target Data: It uses Puppeteer to scrape LinkedIn job postings, specifically applying a 7-day freshness filter to ensure only active jobs are retrieved.

Authentication: Your APIFY_TOKEN is collected via the Streamlit sidebar and securely injected into the Node.js process by the Python backend.

Storage Management: The Python script automatically deletes the job-scraper/storage/ directory before every run to ensure old cached jobs do not pollute your new search results.

Installation & Execution
Set up the Python Environment:
Open your terminal in the root directory, create a virtual environment, and activate it.

Install Python Dependencies:
Run pip install -r requirements.txt to install Streamlit, PyPDF2, Google GenAI, and other required packages.

Set up the Scraper:
Navigate into the scraper directory (cd job-scraper) and run npm install to download the required JavaScript packages (Crawlee/Puppeteer).

Launch the Application:
Return to the root directory and start the UI by running streamlit run app.py.

Configure and Run:
Once the web interface opens, enter your Gemini and Apify API keys in the left sidebar, upload your PDF resume, and navigate to the Job Recommendations tab to begin your search.