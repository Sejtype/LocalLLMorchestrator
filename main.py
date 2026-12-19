"""Run: uvicorn main:app --host 0.0.0.0 --port 8000"""

from fastapi import FastAPI

from health import check_all

app = FastAPI(title="Local LLM Orchestrator")


@app.get("/health")
async def health() -> dict[str, dict]:
    return await check_all()
