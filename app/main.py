from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.database import engine, Base
from app.api.routes import router as student_router

# ──────────────────────────────────────────────
# Logging setup
# ──────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────
# Lifespan: runs on startup & shutdown
# ──────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting up Student Management API...")
    # Auto-create tables if they don't exist (fallback if Alembic not used)
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables verified/created.")
    yield
    logger.info("🛑 Shutting down Student Management API...")


# ──────────────────────────────────────────────
# FastAPI App instance
# ──────────────────────────────────────────────
app = FastAPI(
    title="Student Management API",
    description=(
        "A production-ready REST API for managing student records. "
        "Built with FastAPI, PostgreSQL (Neon), SQLAlchemy, Alembic, and Pydantic."
    ),
    version="1.0.0",
    contact={
        "name": "Backend Team",
        "email": "admin@example.com",
    },
    license_info={"name": "MIT"},
    lifespan=lifespan,
)


# ──────────────────────────────────────────────
# CORS Middleware
# ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # Change to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ──────────────────────────────────────────────
# Global Exception Handler
# ──────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred. Please try again later."},
    )


# ──────────────────────────────────────────────
# Register Routers
# ──────────────────────────────────────────────
app.include_router(student_router, prefix="/api/v1")


# ──────────────────────────────────────────────
# Root Health Check
# ──────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "message": "Welcome to the Student Management API 🎓",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
