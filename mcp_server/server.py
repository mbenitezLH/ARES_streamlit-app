"""
ARES MCP Server - FastMCP with HTTP ASGI App

This version uses FastMCP's proper .http_app() method to expose the
MCP server over HTTP for Genesis auto-discovery.

Architecture:
- FastMCP handles both protocol logic AND HTTP/ASGI interface
- Tools are registered with @mcp.tool() decorator
- ASGI app extracted via mcp.http_app(path="/mcp")
- No manual HTTP routing needed!

Version: 1.2.0
"""

from fastmcp import FastMCP
import json
from pathlib import Path
import logging

from .parsers.ckl_parser import CKLParser
from .parsers.csv_parser import CSVParser
from .schemas.finding_schema import Finding

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastMCP server instance
mcp = FastMCP("ares-mcp-server")


# Register MCP Tools using @mcp.tool() decorator
@mcp.tool()
def parse_ckl(filepath: str) -> dict:
    """
    Parse CKL (Checklist XML) file from any STIG tool to normalized Finding schema.
    
    Args:
        filepath: Absolute path to CKL (XML) file
        
    Returns:
        dict with success, findings list, and count
    """
    try:
        logger.info(f"parse_ckl called with filepath: {filepath}")
        parser = CKLParser()
        findings = parser.parse(filepath)
        result = {
            "success": True,
            "findings": [f.dict() for f in findings],
            "count": len(findings)
        }
        logger.info(f"parse_ckl completed successfully, {len(findings)} findings")
        return result
    except Exception as e:
        logger.error(f"parse_ckl error: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


@mcp.tool()
def parse_csv(filepath: str) -> dict:
    """
    Parse CSV file (from any STIG tool) to normalized Finding schema.
    
    Args:
        filepath: Absolute path to CSV file
        
    Returns:
        dict with success, findings list, and count
    """
    try:
        logger.info(f"parse_csv called with filepath: {filepath}")
        parser = CSVParser()
        findings = parser.parse(filepath)
        result = {
            "success": True,
            "findings": [f.dict() for f in findings],
            "count": len(findings)
        }
        logger.info(f"parse_csv completed successfully, {len(findings)} findings")
        return result
    except Exception as e:
        logger.error(f"parse_csv error: {e}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


# Expose the ASGI application using FastMCP's built-in method
# This returns a proper Starlette/FastAPI ASGI app that handles:
# - MCP protocol routing
# - SSE (Server-Sent Events) for streaming
# - JSON-RPC 2.0 message handling
# - Automatic tool discovery
app = mcp.http_app(path="/mcp")

logger.info("ARES MCP Server initialized with FastMCP")
logger.info("Tools registered: parse_ckl, parse_csv")
logger.info("ASGI app exposed at /mcp endpoint")
