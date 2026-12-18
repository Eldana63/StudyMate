import pickle
import os
from .database import Base, engine, SessionLocal
from . import models
from sqlalchemy.orm import Session
from fastapi import Depends
from fastapi import UploadFile, File, HTTPException
from pathlib import Path
from .Document_processor import process_document
from dotenv import load_dotenv
from llama_index.core import Settings
from llama_index.llms.google_genai import GoogleGenAI
from pathlib import Path
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from llama_index.core import VectorStoreIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from uuid import uuid4
from .agent import build_agent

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
Settings.llm=llm

app = FastAPI(title="StudyMate API")
Base.metadata.create_all(bind=engine)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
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
agent = build_agent(llm, query_engine)

# Create retriever
retriever = index.as_retriever(
    similarity_top_k=3
)


class QuestionRequest(BaseModel):
    question: str
    conversation_id: int | None = None


# Ask StudyMate and save the conversation

@app.post("/ask")
async def ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db)
):
    # Find or create conversation
    if request.conversation_id is not None:
        conversation = db.query(models.Conversation).filter(
            models.Conversation.id == request.conversation_id
        ).first()

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found"
            )
    else:
        conversation = models.Conversation(
            title=request.question[:50]
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Retrieve previous messages BEFORE saving the new question
    previous_messages = (
        db.query(models.Message)
        .filter(
            models.Message.conversation_id == conversation.id
        )
        .order_by(models.Message.id.desc())
        .limit(8)
        .all()
    )

    previous_messages.reverse()

    # Save the user's question
    user_message = models.Message(
        conversation_id=conversation.id,
        role="user",
        content=request.question
    )
    db.add(user_message)
    db.commit()

    # Build conversation context
    history = "\n".join(
        f"{message.role}: {message.content}"
        for message in previous_messages
    )

    conversation_context = f"""
Previous conversation:
{history}

Current question:
{request.question}
"""

    # Ask the agent using conversation context
    response = await agent.run(user_msg=conversation_context)
    answer = str(response)

    # Save the assistant's answer
    assistant_message = models.Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer
    )
    db.add(assistant_message)
    db.commit()

    # Retrieve context for Ragas evaluation
    evaluation_nodes = index.as_retriever(
         similarity_top_k=3
        ).retrieve(request.question)

    contexts = [
       node.node.text
       for node in evaluation_nodes
        ]

    return {
        "question": request.question,
        "answer": answer,
        "conversation_id": conversation.id,
        "contexts": contexts
       }

# Get all saved conversations
@app.get("/conversations")
def get_conversations(db: Session = Depends(get_db)):
    conversations = (
        db.query(models.Conversation)
        .order_by(models.Conversation.id.desc())
        .all()
    )

    return [
        {
            "id": conversation.id,
            "title": conversation.title
        }
        for conversation in conversations
    ]


# Get messages from one conversation
@app.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db)
):
    conversation = db.query(models.Conversation).filter(
        models.Conversation.id == conversation_id
    ).first()

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = (
        db.query(models.Message)
        .filter(models.Message.conversation_id == conversation_id)
        .order_by(models.Message.id)
        .all()
    )

    return {
        "id": conversation.id,
        "title": conversation.title,
        "messages": [
            {
                "role": message.role,
                "text": message.content
            }
            for message in messages
        ]
    }

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    file_path = UPLOAD_DIR / f"{uuid4()}.pdf"

    with open(file_path, "wb") as f:
        f.write(await file.read())

    nodes = process_document(str(file_path))

    index.insert_nodes(nodes)
    test_results = index.as_retriever(
    similarity_top_k=5
     ).retrieve("The course Geography of Ethiopia had been offered to all freshman students")

    print("\nDIRECT RETRIEVAL TEST:")
    for result in test_results:
          print("FILE:", result.node.metadata.get("file_name"))
          print("PAGE:", result.node.metadata.get("page_label"))
          print("TEXT:", result.node.text[:300])
          print("UPLOADED FILE:", file.filename)
          print("UPLOADED CHUNKS:", len(nodes))
          print("TOTAL INDEXED NODES:", len(index.index_struct.nodes_dict))
    return {
        "message": "Document uploaded and processed successfully",
        "filename": file.filename,
        "number_of_chunks": len(nodes)
    }