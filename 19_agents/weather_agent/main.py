from openai import OpenAI
from dotenv import load_dotenv
import os
import requests

# Load environment variables from .env
load_dotenv(override=True)

# Check whether API key exists
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY not found in .env file")

client = OpenAI(api_key=api_key)

def get_weather(city: str):
    url = F"https://wttr.in/{city.lower()}?format=%C+%t"
    response = requests.get(url, verify=False)

    if response.status_code == 200:
        return f" The weather in {city} is {response.text}"

    return "Something went wrong"


def main():
    user_query = input("> ")
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "user", "content": user_query },
        ]
    )

    print(f":bot: {response.choices[0].message.content}")

print(get_weather("goa"))