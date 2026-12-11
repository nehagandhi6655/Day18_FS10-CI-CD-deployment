
from fastapi import FastAPI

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
