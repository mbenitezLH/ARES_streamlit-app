"""
Entry point for running ARES MCP server as a module.

Usage:
    python -m mcp_server
"""

if __name__ == "__main__":
    from .server import mcp
    
    # Use FastMCP's built-in run method
    # FastMCP will handle uvicorn internally with proper ASGI app setup
    mcp.run()
