from google import genai
from dotenv import load_dotenv
import os

from openai import base_url

# Load environment variables from .env
load_dotenv(override=True)

# Check whether API key exists
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(
    api_key=api_key,
)

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Explain how AI works in a few words"
)

print(response.text)