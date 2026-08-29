import os
from dotenv import load_dotenv
from google import genai

# Load environment variables from the .env file
load_dotenv()

# Initialize the modern SDK client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("Fetching available Gemini models...\n")

try:
    # Iterate through all available models in the new SDK
    for m in client.models.list():
        # Check if generateContent is one of the supported methods
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
            
    print("\n✅ Diagnostics complete!")
    
except Exception as e:
    print(f"❌ Error fetching models: {e}")