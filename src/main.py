"""Lightweight HTTP entrypoint (FastAPI) and CLI bridge"""
from fastapi import FastAPI

app = FastAPI(title="Fabric Semantic Modeling Agent")

@app.get("/health")
def health():
    return {"status": "ok"}
