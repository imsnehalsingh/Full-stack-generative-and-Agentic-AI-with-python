
from mem0 import Memory
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Gemini client for generating AI responses
client = genai.Client(api_key=GEMINI_API_KEY)

# Mem0 configuration

config = {
    "version": "v1.1",

    "embedder": {
        "provider": "gemini",
        "config": {
            "api_key": GEMINI_API_KEY,
            "model": "models/gemini-embedding-001",
            "embedding_dims": 768
        }
    },

    "llm": {
        "provider": "gemini",
        "config": {
            "api_key": GEMINI_API_KEY,
            "model": "gemini-3.5-flash-lite",
            "temperature": 0.2
        }
    },

    "vector_store": {
        "provider": "qdrant",
        "config": {
            "host": "localhost",
            "port": 6333,
            "collection_name": "mem0_gemini_768",
            "embedding_model_dims": 768
        }
    }
}

mem_client = Memory.from_config(config)

user_id = "snehal"

while True:
    user_query = input("\nYou: ")

    if user_query.lower() in ["exit", "quit"]:
        break

    search_memory = mem_client.search(
        query=user_query, 
        filters={"user_id": user_id}
        )

    print(search_memory)

    memories = [
        f"ID: {mem.get("id")}\nMemory: {mem.get("memory")}" for mem in search_memory.get("results")
    ]

    print(memories)

    SYSTEM_PROMPT = """
You are a helpful personal AI assistant.

You have access to retrieved memories about the user.

IMPORTANT RULES:
1. Always use the provided memory context when answering
   questions about the user.
2. Treat retrieved memories as factual information
   provided by the user.
3. Never claim that the user has not shared information
   if that information exists in the context.
4. If the answer exists in the context, answer directly.
5. If the answer is not available in the context,
   say you don't know.

"""

    memory_context = "\n".join(memories)

    # Generate response using Gemini
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"""
        {SYSTEM_PROMPT}

        Here is the retrieved context about the user:
        {memory_context}

        User question:
        {user_query}

        Answer using the retrieved context whenever relevant.
        """
    )

    ai_response = response.text

    print("AI:", ai_response)

    # Save conversation in Mem0
    mem_client.add(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
            {"role": "assistant", "content": ai_response}
        ],
        user_id=user_id
    )

    print("Memory has been saved!")
