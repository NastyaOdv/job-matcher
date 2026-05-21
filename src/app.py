import asyncio
import sys
import aiohttp
from contextlib import asynccontextmanager
from fastapi_pagination import add_pagination
from fastapi import FastAPI
from asgi_correlation_id import CorrelationIdMiddleware
from fastapi.responses import ORJSONResponse
from starlette.middleware.cors import CORSMiddleware

from routes import cv
from services.kafka_producer import kafka_producer
from src.logger.logger_config import logger
from src.routes import jobs, tasks

origins = [
    "http://localhost:5173"
]


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    logger.info("🚀 Application starting up...")
    timeout = aiohttp.ClientTimeout(total=10)
    conn = aiohttp.TCPConnector(limit=50)
    session = aiohttp.ClientSession(connector=conn, timeout=timeout)
    app.aio_session = session
    logger.info("🌐 aiohttp.ClientSession initialized successfully")
    try:
        yield
    finally:
        await session.close()
        logger.info(
            "🛑 aiohttp.ClientSession closed. Application shutdown complete.")
        kafka_producer.close()


def get_application() -> FastAPI:
    if sys.platform.startswith("win"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    app = FastAPI(lifespan=app_lifespan,
                  default_response_class=ORJSONResponse, docs_url="/api/docs")
    logger.info("🧪 Documentation enabled (non-production mode)")

    @app.get("/", include_in_schema=False)
    async def root_health():
        return {"status": "ok"}

    @app.get("/health", include_in_schema=False)
    async def health():
        return {"status": "ok"}

    app.include_router(jobs.router)
    app.include_router(cv.router)
    app.include_router(tasks.router)

    logger.info("🧭 All routers successfully included")

    add_pagination(app)
    logger.info("📄 Pagination added")
    app.add_middleware(
        CORSMiddleware,
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True,
        allow_origins=origins
    )
    app.add_middleware(CorrelationIdMiddleware, header_name="X-Request-ID")
    logger.info("🔗 Middleware stack configured")
    return app
