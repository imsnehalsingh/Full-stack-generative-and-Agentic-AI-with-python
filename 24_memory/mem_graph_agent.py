
import os
import json

from dotenv import load_dotenv
from google import genai
from neo4j import GraphDatabase
from mem0 import Memory


# ==========================================
# 1. ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

NEO4J_URI = os.getenv("NEO4J_URI")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")

if not all([
    GEMINI_API_KEY,
    NEO4J_URI,
    NEO4J_USERNAME,
    NEO4J_PASSWORD
]):
    raise ValueError("Missing environment variables in .env")


# ==========================================
# 2. GEMINI CLIENT
# ==========================================

client = genai.Client(
    api_key=GEMINI_API_KEY
)

MODEL_NAME = "gemini-3.5-flash-lite"


# ==========================================
# 3. MEM0 CONFIGURATION
# ==========================================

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
            "model": MODEL_NAME,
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


# ==========================================
# 4. NEO4J CONNECTION
# ==========================================

graph_driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(
        NEO4J_USERNAME,
        NEO4J_PASSWORD
    )
)

graph_driver.verify_connectivity()

print("Connected to Neo4j successfully!")


# ==========================================
# 5. SAVE RELATIONSHIP IN NEO4J
# ==========================================


def save_relationship(
    source,
    source_type,
    relation,
    target,
    target_type
):
    query = """
    MERGE (a:Entity {name: $source})
    SET a.type = $source_type

    MERGE (b:Entity {name: $target})
    SET b.type = $target_type

    MERGE (a)-[r:RELATED_TO {type: $relation}]->(b)

    RETURN a, r, b
    """

    records, summary, keys = graph_driver.execute_query(
        query,
        source=source,
        source_type=source_type,
        relation=relation,
        target=target,
        target_type=target_type
    )

    print("\n--- NEO4J DEBUG ---")
    print("Source:", source)
    print("Relationship:", relation)
    print("Target:", target)
    print("Nodes created:", summary.counters.nodes_created)
    print("Relationships created:", summary.counters.relationships_created)
    print("Result:", records[0].data())
    print("-------------------\n")



# ==========================================
# 6. EXTRACT RELATIONSHIPS USING GEMINI
# ==========================================

def extract_relationships(user_query):

    prompt = f"""
    You are an entity and relationship extraction system.

    Extract ONLY facts explicitly stated by the user.

    Return valid JSON in this exact format:

    {{
        "relationships": [
            {{
                "source": "Snehal",
                "source_type": "Person",
                "relation": "WORKS_AT",
                "target": "Google",
                "target_type": "Company"
            }}
        ]
    }}

    Rules:
    1. Extract only explicitly stated facts.
    2. Do not infer or assume relationships.
    3. Questions are not confirmed facts.
    4. Do not extract hypothetical statements.
    5. If there are no relationships, return an empty list.
    6. Return JSON only, without Markdown.

    User statement:
    {user_query}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    result = json.loads(response.text)
    print("Result", result)

    relationships = result.get("relationships", [])

    for item in relationships:

        save_relationship(
            source=item["source"],
            source_type=item["source_type"],
            relation=item["relation"],
            target=item["target"],
            target_type=item["target_type"]
        )

    print(f"Extracted {len(relationships)} relationships.")


# ==========================================
# 7. SYSTEM PROMPT
# ==========================================

SYSTEM_PROMPT = """
You are a helpful personal AI assistant.

You have access to retrieved memories about the user.

IMPORTANT RULES:

1. Always use the provided memory context when
   answering questions about the user.

2. Treat retrieved memories as factual information
   provided by the user.

3. Never claim that the user has not shared
   information if it exists in the context.

4. If the answer exists in the context,
   answer directly.

5. If the answer is not available in the context,
   say you don't know.
"""


# ==========================================
# 8. MAIN CHAT LOOP
# ==========================================

user_id = "snehal"

print("\nPersonal AI Memory Assistant Started!")
print("Type 'exit' to quit.\n")


try:

    while True:

        user_query = input("\nYou: ").strip()

        if user_query.lower() in ["exit", "quit"]:
            break

        if not user_query:
            continue


        # ----------------------------------
        # STEP 1: SEARCH MEMORIES IN MEM0
        # ----------------------------------

        search_memory = mem_client.search(
            query=user_query,
            filters={"user_id": user_id}
        )

        memories = [
            f"ID: {mem.get('id')}\nMemory: {mem.get('memory')}"
            for mem in search_memory.get("results", [])
        ]

        memory_context = "\n".join(memories)


        # ----------------------------------
        # STEP 2: GENERATE AI RESPONSE
        # ----------------------------------

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=f"""
            {SYSTEM_PROMPT}

            Retrieved memories:
            {memory_context}

            User question:
            {user_query}

            Answer using retrieved memories whenever relevant.
            """
        )

        ai_response = response.text

        print("\nAI:", ai_response)


        # ----------------------------------
        # STEP 3: EXTRACT GRAPH RELATIONSHIPS
        # ----------------------------------

        try:

            extract_relationships(user_query)

        except Exception as e:

            print("Graph extraction error:", e)


        # ----------------------------------
        # STEP 4: SAVE MEMORY IN MEM0
        # ----------------------------------

        mem_client.add(
            messages=[
                {
                    "role": "user",
                    "content": user_query
                },
                {
                    "role": "assistant",
                    "content": ai_response
                }
            ],
            user_id=user_id
        )

        print("\nMemory has been saved!")


finally:

    graph_driver.close()

    print("\nNeo4j connection closed.")
