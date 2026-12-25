# 📄 Async PDF Chatbot -- AI-Powered Document Q&A

An AI-powered PDF chatbot that allows users to upload PDF documents and
ask questions using natural language. Built with FastAPI, LangChain,
LangGraph, and ChromaDB, the application uses Retrieval-Augmented
Generation (RAG) to generate context-aware answers from uploaded
documents.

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

## 🛠️ Tech Stack

  Category                         Technologies
  -------------------------------- --------------
  Programming Language             Python
  Backend Framework                FastAPI
  LLM Framework                    LangChain
  Agent & Workflow Orchestration   LangGraph
  Vector Database                  ChromaDB
  Embeddings                       Hugging Face
  Relational Database              MySQL
  ORM                              SQLAlchemy
  Database Migrations              Alembic
  Authentication                   JWT
  Testing                          Pytest

## 🏗️ Project Architecture

``` text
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
│   └── requirements.txt
│
├── frontend/
│   ├── api/
│   ├── components/
│   ├── views/
│   ├── utils/
│   └── app.py
│
├── pytest.ini
└── README.md
```

## 🔄 RAG Workflow

1. **PDF Upload:** User uploads a PDF document.
2. **Text Extraction:** Extract text from the uploaded PDF.
3. **Text Splitting:** Split extracted text into smaller chunks.
4. **Embedding Generation:** Convert text chunks into vector
    embeddings.
5. **Vector Storage:** Store embeddings in ChromaDB.
6. **Question Processing:** Convert the user's question into an
    embedding.
7. **Similarity Search:** Retrieve relevant document chunks.
8. **Answer Generation:** Pass retrieved context and the question to
    the LLM.
9. **Response:** Generate a context-aware answer for the user.

## 🧠 Conversational Memory

LangGraph is used to maintain conversational state across chat
interactions.

- Maintains conversation history using thread-based state.
- Supports contextual follow-up questions.
- Uses conversation context to improve document retrieval.

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.13+
- MySQL
- Git
- Required API keys for your configured LLM provider.

### 1. Clone the Repository

``` bash
git clone https://github.com/dimplekumardr6-ops/async-pdf-chatbot.git
cd async-pdf-chatbot
```

### 2. Create and Activate a Virtual Environment

``` bash
python -m venv venv
```

**Windows:**

``` bash
venv\Scripts\activate
```

### 3. Install Backend Dependencies

``` bash
cd backend
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file inside the backend directory and configure the
required:

- Database credentials.
- LLM provider API keys.
- JWT settings.
- Application configuration.

**Important:** Never upload your `.env` file or expose API keys and
secrets on GitHub.

### 5. Run Database Migrations

``` bash
alembic upgrade head
```

### 6. Start the FastAPI Server

``` bash
uvicorn app.main:app --reload
```

### 7. Access API Documentation

Open the following URL in your browser:

<http://127.0.0.1:8000/docs>

## 🧪 Testing

Run automated tests using Pytest:

``` bash
pytest -v
```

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

## 🔮 Future Improvements

- Dockerize the backend and frontend applications.
- Configure Docker Compose to manage application services.
- Deploy the application to a cloud hosting platform.
- Configure production-ready environment variables and secrets.
- Implement production logging and monitoring.
- Improve scalability and performance.
- Explore additional RAG optimization techniques.

## 👨‍💻 Author

**Dimple Kumar**

BE -- Information Science & Engineering

GitHub: [@dimplekumardr6-ops](https://github.com/dimplekumardr6-ops)

## 🎥 Project Demo

[Watch DocuChat
Demo](https://drive.google.com/file/d/1KPEDTu1AjVm3rfzVpnvLeY0gvw5x8s-_/view?usp=sharing)

------------------------------------------------------------------------

⭐ If you find this project interesting, feel free to explore the
repository!
