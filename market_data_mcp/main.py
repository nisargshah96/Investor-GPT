from fastapi import FastAPI
from .app.routes import router

app = FastAPI(title="Market Data MCP Server")

app.include_router(router)

@app.get("/health")
async def health():
    return {"status": "ok"}
