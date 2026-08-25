from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.database import Base, engine


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


app = FastAPI(
    title="CDSCO AI Platform",
    description=(
        "AI-assisted regulatory assessment platform "
        "for medical device software. "
        "Combines deterministic CDSCO classification rules, "
        "local regulatory evidence retrieval, "
        "LLM reasoning, "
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


app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


@app.get(
    "/",
    include_in_schema=False
)
def frontend():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )
