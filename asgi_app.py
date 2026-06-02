"""ASGI uygulama modülü - Mali Müşavir MCP Server.

Uzaktan dağıtım için ASGI uygulaması.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

# FastAPI uygulaması
app = FastAPI(
    title="Mali Müşavir MCP Server",
    description="Türkiye Mali Müşavirlik MCP Server - Remote ASGI",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Kök endpoint."""
    return {
        "name": "Mali Müşavir MCP Server",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
async def health():
    """Sağlık kontrolü."""
    return {"status": "healthy", "version": "0.1.0"}


# MCP SSE endpoint'i
try:
    from mcp_server_main import app as mcp_app

    # FastMCP'yi ASGI olarak bağla
    @app.api_route("/mcp/{path:path}", methods=["GET", "POST", "DELETE"])
    async def mcp_endpoint(path: str):
        """MCP SSE endpoint."""
        pass

except ImportError:
    logger.warning("MCP modülü yüklenemedi. SSE endpoint devre dışı.")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)