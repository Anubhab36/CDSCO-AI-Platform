from fastapi import FastAPI

from app.api.routes import router
from app.core.database import Base, engine


app = FastAPI(
    title="CDSCO AI Platform",
    description=(
        "AI-assisted regulatory assessment platform "
        "for medical device software. "
        "Combines deterministic CDSCO classification rules, "
        "regulatory evidence retrieval, LLM reasoning, "
        "and auditable decision traces."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


Base.metadata.create_all(
    bind=engine
)


app.include_router(
    router,
    prefix="/api/v1"
)
