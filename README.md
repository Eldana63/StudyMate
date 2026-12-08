# StudyMate – AI-Powered Electrical Engineering Study Assistant

## 1. Project Overview

StudyMate is an AI-powered study assistant designed to help students understand Fundamentals of Electrical Engineering.

It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from an electrical engineering textbook and generate helpful answers using Google's Gemini AI.

## 2. Project Objectives

- Help students understand difficult electrical engineering concepts.
- Provide answers based on relevant textbook information.
- Make studying and revision easier.
- Explore practical applications of AI and RAG technology.

## 3. Main Features

- Ask questions about electrical engineering.
- Retrieve relevant information from learning materials.
- Generate AI-powered explanations.
- Simple web interface for interacting with the AI assistant.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | API development |
| React | Frontend development |
| Vite | Frontend development environment |
| LlamaIndex | RAG implementation |
| Hugging Face | Text embeddings |
| Gemini API | AI-generated answers |

## 5. System Architecture

1. The student enters a question through the React interface.
2. React sends the question to the FastAPI backend.
3. LlamaIndex retrieves relevant textbook information.
4. Gemini generates an answer using the retrieved information.
5. The answer is returned to the frontend and displayed to the student.

## 6. How to Run the Project

### Requirements
- Python
- Node.js and npm
- Gemini API key

### Backend Setup

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Start the backend from the project root:

```bash
python -m uvicorn backend.main:app --reload
```

Backend documentation:

`http://127.0.0.1:8000/docs`

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local website at:

`http://localhost:5173`

## 7. Current Scope and Limitations

The first version focuses on Fundamentals of Electrical Engineering and uses a selected electrical engineering textbook as its knowledge source.

Live public deployment is still in progress.

## 8. Future Improvements

- Support additional university courses.
- Add practice questions and quizzes.
- Improve the chat interface.
- Include document uploads.
- Add student progress tracking.

## 9. Repository

GitHub: https://github.com/Eldana63/StudyMate