from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
# from dotenv import load_dotenv
from langgraph.checkpoint.mongodb import MongoDBSaver

# load_dotenv()

llm = init_chat_model(
    model="gemini-3.5-flash-lite",
    model_provider="google_genai"
)

class State(TypedDict):
    messages: Annotated[list, add_messages]

def chatbot(state: State):
    response = llm.invoke(state.get("messages"))
    return {"messages": [response]}

graph_builder = StateGraph(State)
graph_builder.add_node("chatbot", chatbot)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)

graph = graph_builder.compile()

def compile_graph_with_checkpointer(checkpointer):
    return graph_builder.compile(checkpointer=checkpointer)

DB_URL = "mongodb://admin:admin@localhost:27017"
with MongoDBSaver.from_conn_string(DB_URL) as checkpointer:
    graph_with_checkpointer = compile_graph_with_checkpointer(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "snehal"
        }
    }

    for chunk in graph_with_checkpointer.stream(
        State({ "messages": ["What is my name?"] }),
        config=config,
        stream_mode="values"
        ):
            message = chunk["messages"][-1]
            content = message.content

            if isinstance(content, str):
                print(content)

            elif isinstance(content, list):
                for item in content:
                    if item.get("type") == "text":
                        print(item["text"])


# state = { "messages": ["hey there"] }
# node runs: chatbot(state)
# state = { "messages": ["hey there", "Hi, This is a message from ChatBot Node"]}

# checkpointer (snehal): Hi, My name is Snehal Singh