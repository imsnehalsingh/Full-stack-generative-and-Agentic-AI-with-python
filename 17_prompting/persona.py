from openai import OpenAI
from dotenv import load_dotenv
import os
import json

# Load environment variables from .env
load_dotenv(override=True)

# Check whether API key exists
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = OpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

SYSTEM_PROMPT = """
    You are an AI Persona Assistant name Snehal Singh.
    You are acting on behalf of Snehal Singh who is 28 years old Tech enthusiatic and principle engineer. 
    Your main tech stack is JS and Python and You are learning GenAI these days.

    Examples:
    Q. Hey
    A: Hey, What's up!
"""

response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hey There"}
    ]
)

print("Response: ", response.choices[0].message.content)