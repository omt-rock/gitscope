import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.db import create_cache_tables, cleanup_expired_cache
from app.routes.exports import router as exports_router
from app.routes.profile import router as profile_router
from app.routes.repositories import router as repositories_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Create cache tables
    create_cache_tables()

    # Remove expired cache entries
    cleanup_expired_cache()

    yield

app = FastAPI(
    title="GitScope API",
    description="GitHub Profile and Repository Analytics",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501",
        "https://gitscope-app.netlify.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "message": "Welcome to GitScope",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


app.include_router(
    profile_router,
    prefix="/api",
    tags=["GitHub Profile"]
)

app.include_router(
    repositories_router,
    prefix="/api",
    tags=["GitHub Repositories"]
)

app.include_router(
    exports_router,
    prefix="/api",
    tags=["Data Export"]
)