from fastapi import FastAPI
from app.routers.auth import auth_router
from app.routers.chat import chat_router
from app.routers.document import document_router
from app.routers.protected import router as protected_router
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler
from app.core.limiter import limiter
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(
    title="Async PDF Chatbot",
    description="AI-powered PDF Question Answering System",
    version="1.0.0"
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501",
        "http://192.168.1.105:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)

app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(document_router)
app.include_router(protected_router)

@app.get("/")
async def home():
    return {
        "message":"Welcome to Async PDF Chatbot",
        "status":"running"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}