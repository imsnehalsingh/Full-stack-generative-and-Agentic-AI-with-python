from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv(override=True)

# Check whether API key exists
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = OpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/"
)

response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=[
        {"role": "system", "content": "You are an expert in Maths and only and only answer maths related questions. That if the query is not related to math just say sorry and do not answer that"},
        {"role": "user", "content": "Hey Can you code a python program that can print hello"}
    ]
)

print(response.choices[0].message.content)