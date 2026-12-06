from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import get_settings
from app.database.database import Base, engine, migrate_sqlite_schema
from app.governance.config import load_governance_config

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_governance_config()
    Base.metadata.create_all(bind=engine)
    migrate_sqlite_schema()
    yield


app = FastAPI(title=settings.app_name, version="1.0.0", docs_url="/docs", redoc_url=None, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS", "HEAD"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/health")
async def health_alias():
    return {"status": "healthy", "database": "sqlite"}
