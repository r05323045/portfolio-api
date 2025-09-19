from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import holdings, dashboard, subscriptions
from .db import engine, Base

def create_app() -> FastAPI:
    app = FastAPI(title="Portfolio API", version="0.2.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ★ 啟動時建表（MVP；之後改 Alembic）
    @app.on_event("startup")
    def on_startup():
        Base.metadata.create_all(bind=engine)

    app.include_router(holdings.router, prefix="/api", tags=["holdings"])
    app.include_router(dashboard.router, prefix="/api", tags=["dashboard"])
    app.include_router(subscriptions.router, prefix="/api", tags=["subscriptions"])

    @app.get("/healthz")
    def healthz():
        return {"ok": True}

    return app

app = create_app()
