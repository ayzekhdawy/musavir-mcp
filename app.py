"""ASGI uygulaması - Mali Müşavir MCP Server.

Bu modül, MCP sunucusunu bir ASGI uygulaması olarak çalıştırır.
Uvicorn veya benzeri bir ASGI sunucusu ile kullanılabilir.

Kullanım:
    uvicorn app:app --host 0.0.0.0 --port 8080
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from mcp_server_main import app as mcp_app

logger = logging.getLogger(__name__)

# FastAPI uygulaması
api = FastAPI(
    title="Mali Müşavir MCP Server",
    description="Türkiye Mali Müşavirlik MCP Server - ASGI Uygulaması",
    version="0.1.0",
)

# CORS middleware
api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@api.get("/")
async def root():
    """Kök endpoint - sunucu bilgisi."""
    return {
        "name": "Mali Müşavir MCP Server",
        "version": "0.1.0",
        "description": "Türkiye Mali Müşavirlik MCP Server",
        "endpoints": {
            "health": "/health",
            "docs": "/docs",
            "mcp": "/mcp",
        },
    }


@api.get("/health")
async def health():
    """Sağlık kontrolü endpoint'i."""
    return {
        "status": "healthy",
        "version": "0.1.0",
        "services": [
            "resmi_gazete",
            "mevzuat",
            "gib",
            "ivd",
            "sgk",
            "iskur",
            "turmob",
            "ismmmo",
        ],
    }


# MCP sunucusunu ASGI uygulamasına bağla
# FastMCP'nin ASGI mount desteği
try:
    api.mount("/mcp", mcp_app)
except Exception as e:
    logger.warning(f"MCP mount hatası: {e}. SSE transport kullanılacak.")