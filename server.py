"""Railway ASGI uygulaması - SSE tabanlı MCP Server.

Railway'de SSE (Server-Sent Events) modunda çalışan MCP sunucusu.
Uzaktan MCP istemcileri bu sunucuya bağlanabilir.

Kullanım:
    # Lokal test
    python server.py

    # Railway'de otomatik başlatılır (Procfile üzerinden)

Claude Desktop yapılandırması:
    {
        "mcpServers": {
            "mali-musavir": {
                "url": "https://musavir-mcp.up.railway.app/sse"
            }
        }
    }
"""

import logging
import os

from mcp_server_main import app as mcp_app

logger = logging.getLogger(__name__)

# Railway portu
PORT = int(os.environ.get("PORT", "8080"))
HOST = os.environ.get("MCP_HOST", "0.0.0.0")


def main():
    """Railway'de MCP sunucusunu SSE modunda başlatır."""
    logger.info(f"Mali Müşavir MCP Server başlatılıyor... Host: {HOST}, Port: {PORT}")

    # SSE transport ile başlat
    # FastMCP v3 transport seçenekleri: "http", "stdio", "sse", "streamable-http"
    mcp_app.run(
        transport="sse",
        host=HOST,
        port=PORT,
        show_banner=True,
    )


if __name__ == "__main__":
    main()