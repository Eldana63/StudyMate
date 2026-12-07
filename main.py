import pickle
import os
from llama_index.core import VectorStoreIndex, Settings
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from dotenv import load_dotenv
from llama_index.llms.google_genai import GoogleGenAI

'''print("Files in project folder:")

for file in os.listdir("."):
    print(file)
# STEP 1: Load our embedding model
embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)

# STEP 2: Tell LlamaIndex to use this model
Settings.embed_model = embed_model
# Load the saved embedded nodes
with open("embedded_nodes.pkl", "rb") as file:
    nodes = pickle.load(file)

# Create the vector index
index = VectorStoreIndex(nodes)

# STEP 5: Create a retriever
retriever = index.as_retriever(
    similarity_top_k=3
)

# STEP 6: Ask a question
query = "What is Ohm's law?"

# STEP 7: Retrieve relevant chunks
results = retriever.retrieve(query)

for i, result in enumerate(results):
    print(f"\nResult {i+1}:")
    print("Score:", result.score)
    print("Text:", repr(result.node.get_content()))
# Load API key from .env
load_dotenv()

# Initialize Gemini
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

llm = GoogleGenAI(
    model="gemini-3.5-flash-lite",
    api_key=api_key
)

# STEP 9: Create a query engine
query_engine = index.as_query_engine(
    llm=llm,
    similarity_top_k=3
)

# STEP 10: Generate an answer
response = query_engine.query(query)

# STEP 11: Display the answer
print("\nStudyMate Answer:")
print(response)
'''
import pickle

# Load chunks
with open("chunks.pkl", "rb") as file:
    chunks = pickle.load(file)

# Load embedded nodes
with open("embedded_nodes.pkl", "rb") as file:
    nodes = pickle.load(file)

print("Chunks type:", type(chunks))
print("Nodes type:", type(nodes))

print("Number of chunks:", len(chunks))
print("Number of nodes:", len(nodes))

