import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

genai.configure(api_key=api_key)

print("Connecting to Gemini...")

model = genai.GenerativeModel("models/gemini-2.5-flash")

print("Sending request...")

response = model.generate_content(
    "Say hello to EduAccess AI."
)

print("Response received!")
print(response.text)