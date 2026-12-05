"""FastAPI application entry point — Dr. Farah VIP Urgent Care API.

Phase 1: website + booking foundation. No clinical AI.
"""

import logging
from contextlib import asynccontextmanager
from threading import Event, Thread

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import Base, _get_engine
from app.routers import admin, appointments, booking, health, patient_registration
from app.services import telegram_notifications

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

# Request body logging is deliberately disabled — patient data must never
# appear in logs. Structured metadata only.
logging.getLogger("uvicorn.access").addFilter(
    lambda record: not any(
        word in record.getMessage().lower()
        for word in ("password", "token", "secret")
    )
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup (safe — no data loss)."""
    Base.metadata.create_all(bind=_get_engine())
    stop = Event()
    worker = None
    if telegram_notifications.enabled(settings):
        worker = Thread(
            target=telegram_notifications.run_worker,
            args=(settings, stop), name="telegram-outbox", daemon=True,
        )
        worker.start()
    elif settings.TELEGRAM_ADMIN_ENABLED:
        logging.getLogger(__name__).warning("Telegram admin notifications are enabled but configuration is invalid")
    try:
        yield
    finally:
        if worker is not None:
            stop.set()
            worker.join(timeout=20)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Dr. Farah VIP Urgent Care API",
        version="0.1.0",
        docs_url="/api/docs",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    # CORS — origins from ConfigMap / environment.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    # Health endpoints.
    app.include_router(health.router, prefix="/api/v1/health")

    # Admin endpoints (Keycloak-protected).
    app.include_router(admin.router, prefix="/api/v1")

    # Booking endpoints.
    app.include_router(booking.router, prefix="/api/v1")

    # Scheduling endpoints (services, availability, appointments).
    app.include_router(appointments.router, prefix="/api/v1")

    # Online patient registration — draft/save/resume/submit.
    app.include_router(patient_registration.router, prefix="/api/v1")

    return app


app = create_app()
