from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.router import api_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.session import SessionLocal
from scripts.create_admin import seed_admin


@asynccontextmanager
async def lifespan(app: FastAPI):
     seed_admin()
     yield


app = FastAPI(title="School Management System", version="0.1.0", lifespan=lifespan)

app.add_middleware(
     CORSMiddleware,
     allow_origins=settings.CORS_ORIGINS,
     allow_credentials=settings.CORS_ORIGINS != ["*"],
     allow_methods=["*"],
     allow_headers=["*"],
)

register_exception_handlers(app)
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["Health"])
async def root():
     return {
          "app": "School Management System",
          "version": "0.1.0",
          "docs": "/docs",
          "health": "/health",
     }


@app.get("/health", tags=["Health"])
async def health():
     with SessionLocal() as db:
          db.execute(text("SELECT 1"))
     return {"status": "ok", "database": "ok"}