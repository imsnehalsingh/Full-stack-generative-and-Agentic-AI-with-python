from openai import OpenAI

import os
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

response = client.chat.completions.create(
    model="gpt-5-mini",
    messages=[
        {"role": "user", "content": [
            {"type": "text", "text": "Generate a caption for this image in 50 words"},
            {"type": "image_url", "image_url": {"url": "https://images.pexels.com/photos/41372571/pexels-photo-41372571.jpeg"}},
        ]},
    ],
)

print(response.choices[0].message.content)