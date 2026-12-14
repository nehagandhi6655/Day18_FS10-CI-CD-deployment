
import logging
import os
from time import perf_counter, sleep

from fastapi import FastAPI, HTTPException, Request
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from observability.telemetry import (
    record_api_metrics,
    record_llm_metric,
    setup_telemetry,
)

# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger("day18-fs10-api")

# Create a reusable database engine
database_url = os.getenv("DATABASE_URL")

engine = (
    create_engine(database_url, pool_pre_ping=True)
    if database_url
    else None
)

app = FastAPI(
    title="Day 18 CI/CD Application",
    description="FastAPI application with OpenTelemetry observability",
    version="1.0.0",
)

# Initialize OpenTelemetry instrumentation
tracer = setup_telemetry(app, engine)

@app.middleware("http")
async def collect_api_metrics(request: Request, call_next):
    start_time = perf_counter()

    response = await call_next(request)

    duration_ms = (perf_counter() - start_time) * 1000

    route = request.url.path

    record_api_metrics(
        method=request.method,
        route=route,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )

    return response

@app.get("/demo-llm")
def demo_llm():
    with tracer.start_as_current_span("llm.demo_call") as span:
        start_time = perf_counter()

        # Simulate a short LLM processing delay
        sleep(0.25)

        input_tokens = 24
        output_tokens = 16
        record_llm_metric()
        latency_ms = (perf_counter() - start_time) * 1000

        span.set_attribute("llm.provider", "simulation")
        span.set_attribute("llm.operation.name", "demo_completion")
        span.set_attribute("llm.request.input_tokens", input_tokens)
        span.set_attribute("llm.response.output_tokens", output_tokens)
        span.set_attribute("llm.latency_ms", latency_ms)
        span.set_attribute("demo.simulated", True)

        logger.info(
            "Simulated LLM operation completed: latency_ms=%.2f, "
            "input_tokens=%d, output_tokens=%d",
            latency_ms,
            input_tokens,
            output_tokens,
        )

        return {
            "operation": "simulated_llm_call",
            "simulated": True,
            "latency_ms": round(latency_ms, 2),
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }

@app.get("/")
def home():
    logger.info("Home endpoint accessed")

    return {
        "message": "Welcome to Day 18 FS10",
        "status": "success",
    }


@app.get("/health")
def health_check():
    logger.info("Health endpoint accessed")

    return {
        "status": "healthy",
    }


@app.get("/db-health")
def database_health():
    if engine is None:
        logger.error("Database URL is not configured")
        raise HTTPException(
            status_code=503,
            detail="Database URL is not configured",
        )

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("Database connection successful")

        return {
            "database": "connected",
            "status": "healthy",
        }

    except SQLAlchemyError:
        logger.exception("Database connection failed")
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
        )
