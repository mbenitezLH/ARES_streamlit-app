"""
Entry point for running ARES MCP server as a module.

Usage:
    python -m mcp_server
"""

import asyncio
from .server import main

if __name__ == "__main__":
    asyncio.run(main())
