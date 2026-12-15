
from pathlib import Path

from langchain_docling.loader import DoclingLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore


pdf_path = Path(__file__).parent / "flutter.pdf"

# 1. Load PDF using Docling
loader = DoclingLoader(file_path=pdf_path)
docs = loader.load()

print(f"Documents loaded: {len(docs)}")

# 2. Split documents into chunks
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=400
)

chunks = text_splitter.split_documents(docs)

print(f"Total chunks: {len(chunks)}")

# 3. Initialize OpenAI embeddings
embedding_model = OpenAIEmbeddings(
    model="text-embedding-3-large"
)

# 4. Store embeddings in Qdrant
vector_store = QdrantVectorStore.from_documents(
    documents=chunks,
    embedding=embedding_model,
    url="http://localhost:6333",
    collection_name="learning_rag"
)

print("Indexing of documents done!")
