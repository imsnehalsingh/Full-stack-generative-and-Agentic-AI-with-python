# Chai of Thought Prompting

from curses import raw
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

SYSTEM_PROMPT = f"""
    You're an expert AI Assistant in resolving user queries using chain of thought.
    You work on START, PLAN and OUTPUT steps.
    You need to first PLAN what needs to be done. The PLAN can be multiple steps.
    Once you think enough PLAN has been done, finally you can give an OUTPUT.

    Rules:
    - Strictly Follow the given JSON output format
    - Only run one step at a time.
    - The sequence of steps is START (where user gives an input), PLAN (That can be multiple times) and finally OUTPUT (which is going to the displayed to the user).

    Output JSON Format:
    {{"step": "START | PLAN | OUTPUT", "content": "string"}}

    Example:
    START: Hey, Can you solve 2 + 3 * 5 / 10
    PLAN: {{"step": "PLAN": "content": "Seems like user is interested in math problem"}}
    PLAN: {{"step": "PLAN": "content": "looking at the problem, we should solve this using BODMAS method"}}
    PLAN: {{"step": "PLAN": "content": "Yes, The BODMAS is correct thing to be done here"}}
    PLAN: {{"step": "PLAN": "content": "first we must multiply 3 * 5 which is 15"}}
    PLAN: {{"step": "PLAN": "content": "Now the new question is 2 + 15 / 10"}}
    PLAN: {{"step": "PLAN": "content": "We must perform divide that is 15 / 10 = 1.5"}}
    PLAN: {{"step": "PLAN": "content": "Now the new equation is 2 + 1.5"}}
    PLAN: {{"step": "PLAN": "content": "Now finally lets perform the add"}}
    PLAN: {{"step": "PLAN": "content": "Great, we have solved and finally left with 3.5 as answer"}}
    OUTPUT: {{"step": "OUTPUT": "content": "3.5"}}
"""

print("\n\n\n")


message_history = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

user_query = input("👉🏻 ")
message_history.append({"role": "user", "content": user_query})

while True:
    response = client.chat.completions.create(
        model= "gemini-3.5-flash-lite",
        response_format= {"type": "json_object"},
        messages=message_history
    )
    raw_result = response.choices[0].message.content
    message_history.append({"role": "user", "content": raw_result})
    parsed_result = json.loads(raw_result)


    if parsed_result.get("step") == "START":
        print("🔥", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "PLAN":
        print("🧠", parsed_result.get("content"))
        continue

    if parsed_result.get("step") == "OUTPUT":
        print("🤖", parsed_result.get("content"))
        break

print("\n\n\n")

"""
Output:

👉🏻 Hey can you solve 2 + 3 / 10 * 6 * 4 / 1 - 50
🧠 Analyze the user query to solve the mathematical expression: 2 + 3 / 10 * 6 * 4 / 1 - 50 using BODMAS/PEMDAS.
🧠 Apply the BODMAS rule to evaluate the expression step by step. First, identify all multiplication and division operations from left to right.
🧠 The expression is 2 + 3 / 10 * 6 * 4 / 1 - 50. Processing multiplication and division from left to right: first, 3 / 10 = 0.3.
🧠 Next, multiply 0.3 * 6 = 1.8.
🧠 Next, multiply 1.8 * 4 = 7.2.
🧠 Next, divide 7.2 / 1 = 7.2.
🧠 Now the expression simplifies to 2 + 7.2 - 50.
🧠 Now perform addition and subtraction from left to right: first, 2 + 7.2 = 9.2.
🧠 Finally, perform the subtraction: 9.2 - 50 = -40.8.
🤖 -40.8
"""