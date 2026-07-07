"""FastAPI application entry point: setup, CORS, error handling, and startup seeding."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging_config import configure_logging, get_logger
from app.database.seed import run_seed
from app.database.session import Base, engine
from app.routers import admin, auth, cart, categories, orders, products, wishlist
from app.services.exceptions import AppError

import app.models  # noqa: F401  ensure all models are registered on Base.metadata

configure_logging()
logger = get_logger("app")


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create tables and seed data on startup."""
    Base.metadata.create_all(bind=engine)
    run_seed()
    logger.info("Application startup complete.")
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Production-grade 3-tier e-commerce API (React + FastAPI + SQLite).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    """Translate domain errors into JSON HTTP responses."""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_error_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    errors = exc.errors()
    message = "Validation error"
    if errors:
        first = errors[0]
        loc = ".".join(str(p) for p in first.get("loc", []) if p != "body")
        message = f"{loc}: {first.get('msg')}" if loc else first.get("msg", message)
    return JSONResponse(status_code=422, content={"detail": message})


@app.exception_handler(Exception)
async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.PROJECT_NAME}


for r in (auth, products, categories, cart, wishlist, orders, admin):
    app.include_router(r.router)
