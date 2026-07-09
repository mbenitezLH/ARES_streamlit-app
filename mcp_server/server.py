"""
MCP Server for ARES STIG scan output parsing.

Exposes two format-based tools to Genesis agents:
1. parse_ckl(filepath: str) -> dict  # Handles CKL (Checklist XML) from any STIG tool
2. parse_csv(filepath: str) -> dict  # Handles CSV from any STIG tool (with classification banners)

Both tools return List[Finding] in normalized schema.

Note: CKLB files (Checklist JSON format) require separate parser - future enhancement.
"""

from mcp.server.fastmcp import FastMCP
import json
from pathlib import Path

from .parsers.ckl_parser import CKLParser
from .parsers.csv_parser import CSVParser
from .schemas.finding_schema import Finding

# Create FastMCP server for HTTP mode (required for Genesis)
mcp = FastMCP("ares-mcp-server")

# Expose the ASGI app for uvicorn
# FastMCP may have an internal '_app' or similar attribute for the ASGI app
# Try to access it, fallback to mcp itself
try:
    app = getattr(mcp, '_app', getattr(mcp, 'app', mcp))
except:
    app = mcp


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
        parser = CKLParser()
        findings = parser.parse(filepath)
        return {
            "success": True,
            "findings": [f.dict() for f in findings],
            "count": len(findings)
        }
    except Exception as e:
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
        parser = CSVParser()
        findings = parser.parse(filepath)
        return {
            "success": True,
            "findings": [f.dict() for f in findings],
            "count": len(findings)
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# Run FastMCP server (HTTP mode for Genesis)
if __name__ == "__main__":
    # Use FastMCP's built-in run method
    # It will automatically configure uvicorn
    mcp.run()
