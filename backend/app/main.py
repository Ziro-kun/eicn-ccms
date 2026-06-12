from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine
from app.routes import dashboard, task, customer, line, close, statistics, settings
import app.models  # noqa: F401 — 모든 모델을 import해야 Base.metadata에 등록됨

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="클라우드고객센터 관리 시스템",
    description="LG U+ Cloud Contact Center 구독형 IPCC 관리 시스템",
    version="1.0.0"
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite / dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(dashboard.router)
app.include_router(task.router)
app.include_router(customer.router)
app.include_router(line.router)
app.include_router(close.router)
app.include_router(statistics.router)
app.include_router(settings.router)


@app.get("/")
def read_root():
    return {
        "message": "클라우드고객센터 관리 시스템 API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}
