from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver
from sqlalchemy.engine import make_url
from app.config import settings
from app.api.router import api_router
from app.utils.exception_handler import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the PostgreSQL connection pool and
    LangGraph checkpoint persistence lifecycle.
    """

    database_url = make_url(settings.DATABASE_URL)

    checkpoint_database_url = database_url.set(
        drivername="postgresql"
    ).render_as_string(hide_password=False)

    connection_pool = ConnectionPool(
        conninfo=checkpoint_database_url,
        min_size=1,
        max_size=10,
        open=False,
        kwargs={
            "autocommit": True,
            "prepare_threshold": 0,
        },
    )

    try:
        connection_pool.open(wait=True)

        checkpointer = PostgresSaver(connection_pool)

        # Create LangGraph checkpoint tables if they do not exist.
        checkpointer.setup()

        app.state.checkpointer = checkpointer
        app.state.checkpoint_pool = connection_pool

        yield

    finally:
        connection_pool.close()


app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-agent AI system for billing investigation and dispute resolution.",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(api_router)


@app.get("/")
def root():
    return {
        "message": "AI Billing & Dispute Resolution System is running",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
    }
