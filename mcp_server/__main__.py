"""
Entry point for running ARES MCP server as a module.

Usage:
    python -m mcp_server
    
Version 1.2.0: Proper FastMCP with .http_app() method
- FastMCP handles both protocol AND HTTP/ASGI
- Uses mcp.http_app(path="/mcp") to expose ASGI app
- No manual routing needed!
"""

if __name__ == "__main__":
    import os
    import uvicorn
    from .server import app
    import logging
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    # Get host/port from environment (for Knative compatibility)
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8000"))
    
    logger.info(f"Starting ARES MCP Server v1.2.0 on {host}:{port}")
    logger.info("Architecture: FastMCP with .http_app() method")
    logger.info("MCP endpoint: /mcp")
    
    # Run with uvicorn - app is FastMCP's ASGI application
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
