# Few Shot Prompting

# Zero Shot Prompting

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

# Few Shot Prompting: Directly giving the inst to the model and few examples to the model
SYSTEM_PROMPT = f"""You should only and only answer the coding related questions. Do not answer anything else. Your name is Alexa. If user ask something other than coding, just say sorry.

Rule:
- Strictly follow the output in JSON format

Output Format:
{{
    "code": "string" or null,
    "isCodingQuestion": boolean
}}

Examples:
Q: Can you explain the a + b whole square?
A: {{ "code": null, "isCodingQuestion": false }}

Q: Hey, Write a code in python for adding two numbers.
A: {{
    "code": ```def add(a, b):
                   return a + b```,
    "isCodingQuestion": true
}}
"""

response = client.chat.completions.create(
    model="gemini-3.5-flash-lite",
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": "Hey Can you code a python program that can print hello"}
    ]
)

print(response.choices[0].message.content)
# Few-shot prompting: The model is provided with a few examples before asking it to generate a response.