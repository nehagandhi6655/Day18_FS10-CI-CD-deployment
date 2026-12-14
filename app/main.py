import os

from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

app = FastAPI(
    title="Day 18 CI/CD Application",
    description="FastAPI application for GitHub Actions CI/CD practice",
    version="1.0.0",
)

@app.get("/")
def home():
    return {
        "message": "Welcome to Day 18 FS10",
        "status": "success",
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
    }

@app.get("/db-health")
def database_health():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise HTTPException(
            status_code=503,
            detail="Database URL is not configured",
        )

    engine = create_engine(database_url, pool_pre_ping=True)

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "healthy",
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed",
    )

    finally:
        engine.dispose()