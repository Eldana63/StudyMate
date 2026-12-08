import pickle
import os
from dotenv import load_dotenv
from llama_index.core import Settings
from llama_index.llms.google_genai import GoogleGenAI
from pathlib import Path
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from llama_index.core import VectorStoreIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
# Load environment variables from the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

# Initialize Gemini
llm = GoogleGenAI(
    model="gemini-3.5-flash-lite",
    api_key=api_key
)

app = FastAPI(title="StudyMate API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def home():
    return {
        "message": "Welcome to StudyMate!",
        "status": "Backend is running"
    }
# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Load saved nodes
with open(BASE_DIR / "embedded_nodes.pkl", "rb") as file:
    nodes = pickle.load(file)
embed_model = HuggingFaceEmbedding(
    model_name="BAAI/bge-small-en-v1.5"
)
# Create searchable index
index = VectorStoreIndex(
    nodes,
    embed_model=embed_model
)

query_engine = index.as_query_engine(
    llm=llm,
    similarity_top_k=3
)

# Create retriever
retriever = index.as_retriever(
    similarity_top_k=3
)

class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
def ask_question(request: QuestionRequest):

    query = request.question

    response = query_engine.query(query)

    return {
        "question": query,
        "answer": str(response)
    }