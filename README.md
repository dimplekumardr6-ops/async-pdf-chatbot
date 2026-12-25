# 📄 Async PDF Chatbot – AI-Powered Document Q&A

An AI-powered PDF chatbot that allows users to upload PDF documents and ask questions using natural language. Built with FastAPI, LangChain, LangGraph, and ChromaDB, the application uses Retrieval-Augmented Generation (RAG) to generate context-aware answers from uploaded documents.

## 🚀 Features

### 🔐 Authentication & Security

- User registration and login.
- JWT-based authentication.
- Access token and refresh token management.
- Refresh token rotation and revocation.
- Password hashing and validation.
- Forgot password and password reset functionality.
- Protected API endpoints.

### 📚 Document Management

- Upload PDF documents.
- Extract text from PDF files.
- Split documents into smaller chunks.
- Generate embeddings for document chunks.
- Store and retrieve document embeddings using ChromaDB.

### 🤖 AI-Powered Chat

- Ask questions about uploaded PDF documents.
- Context-aware responses using RAG.
- Semantic similarity search for relevant document chunks.
- LLM-powered answer generation.
- Conversational memory using LangGraph.
- Contextual follow-up questions.

### ⚡ Backend & Testing

- Asynchronous API development using FastAPI.
- SQLAlchemy database integration.
- Database migrations using Alembic.
- API testing using Pytest.
- Docker and Docker Compose configuration.

## 🛠️ Tech Stack

| Category | Technologies |
| --- | --- |
| Programming Language | Python |
| Backend Framework | FastAPI |
| LLM Framework | LangChain |
| Agent & Workflow Orchestration | LangGraph |
| Vector Database | ChromaDB |
| Embeddings | Hugging Face |
| Relational Database | MySQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| Testing | Pytest |
| Containerization | Docker |

## 🏗️ Project Architecture

```text
async_pdf_chatbot/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── vectorstore/
│   │   └── ...
│   │
│   ├── migrations/
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── api/
│   ├── components/
│   ├── views/
│   ├── utils/
│   └── app.py
│
├── docker-compose.yml
├── pytest.ini
└── README.md
```

## 🔄 RAG Workflow

1. **PDF Upload:** User uploads a PDF document.
2. **Text Extraction:** Extract text from the uploaded PDF.
3. **Text Splitting:** Split extracted text into smaller chunks.
4. **Embedding Generation:** Convert text chunks into vector embeddings.
5. **Vector Storage:** Store embeddings in ChromaDB.
6. **Question Processing:** Convert the user's question into an embedding.
7. **Similarity Search:** Retrieve relevant document chunks.
8. **Answer Generation:** Pass retrieved context and the question to the LLM.
9. **Response:** Generate a context-aware answer for the user.

## 🧠 Conversational Memory

LangGraph is used to maintain conversational state across chat interactions.

- Maintains conversation history using thread-based state.
- Supports contextual follow-up questions.
- Uses conversation context to improve document retrieval.

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.13+
- MySQL
- Git
- Required API keys for your configured LLM provider.

### 1. Clone the repository

```bash
git clone https://github.com/dimplekumardr6-ops/async-pdf-chatbot.git

cd async-pdf-chatbot
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### 3. Install backend dependencies

```bash
cd backend

pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file inside the backend directory and configure the required database credentials, API keys, JWT settings, and application configuration.

Do not upload your `.env` file to GitHub.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the FastAPI server

```bash
uvicorn app.main:app --reload
```

### 7. Access API documentation

Open:

<http://127.0.0.1:8000/docs>

## 🧪 Testing

Run automated tests using Pytest:

```bash
pytest -v
```

## 🐳 Docker

The project includes Docker and Docker Compose configuration for containerized development and deployment.

## 🎯 Learning Outcomes

Through this project, I gained practical experience in:

- Building asynchronous REST APIs using FastAPI.
- Implementing JWT authentication and refresh token rotation.
- Developing RAG pipelines.
- Working with vector databases and embeddings.
- Integrating LLMs using LangChain.
- Managing conversational workflows using LangGraph.
- Implementing database relationships and migrations.
- Writing automated tests using Pytest.
- Containerizing applications using Docker.

## 👨‍💻 Author

### Dimple Kumar

BE – Information Science & Engineering

GitHub: [@dimplekumardr6-ops](https://github.com/dimplekumardr6-ops)

---

⭐ If you find this project interesting, feel free to explore the repository!
