from app.api.auth import router as auth_router
from app.api.routes import router
from app.core.config import get_settings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

settings = get_settings()
app = FastAPI(title=settings.app_name, version="1.0.0", docs_url="/docs", redoc_url=None)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS", "HEAD"],
    allow_headers=["*"],
)
app.include_router(router)
app.include_router(auth_router)


@app.get("/health")
async def health():
    return {"status": "healthy", "mode": settings.app_mode.lower()}
