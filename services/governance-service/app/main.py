from app.api.routes import router
from app.core.config import get_settings
from app.governance.config import load_governance_config
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()


load_governance_config()


app = FastAPI(title=settings.app_name, version="1.1.0", docs_url="/docs", redoc_url=None)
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
    return {"status": "healthy", "storage": "ephemeral"}
