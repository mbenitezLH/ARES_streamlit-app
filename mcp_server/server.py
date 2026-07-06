"""
MCP Server for ARES STIG scan output parsing.

Exposes two format-based tools to Genesis agents:
1. parse_ckl(filepath: str) -> dict  # Handles CKL (Checklist XML) from any STIG tool
2. parse_csv(filepath: str) -> dict  # Handles CSV from any STIG tool (with classification banners)

Both tools return List[Finding] in normalized schema.

Note: CKLB files (Checklist JSON format) require separate parser - future enhancement.
"""

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp import types
import json
from pathlib import Path

from .parsers.ckl_parser import CKLParser
from .parsers.csv_parser import CSVParser
from .schemas.finding_schema import Finding

app = Server("ares-mcp-server")


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """List available parsing tools."""
    return [
        types.Tool(
            name="parse_ckl",
            description="Parse CKL (Checklist XML) file from any STIG tool to normalized Finding schema. Note: CKLB (JSON format) requires separate parser.",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Absolute path to CKL (XML) file"
                    }
                },
                "required": ["filepath"]
            }
        ),
        types.Tool(
            name="parse_csv",
            description="Parse CSV file (from any STIG tool) to normalized Finding schema",
            inputSchema={
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "Absolute path to CSV file"
                    }
                },
                "required": ["filepath"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Execute parsing tool and return results."""
    try:
        if name == "parse_ckl":
            parser = CKLParser()
            findings = parser.parse(arguments["filepath"])
            result = {
                "success": True,
                "findings": [f.dict() for f in findings],
                "count": len(findings)
            }
            return [types.TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        elif name == "parse_csv":
            parser = CSVParser()
            findings = parser.parse(arguments["filepath"])
            result = {
                "success": True,
                "findings": [f.dict() for f in findings],
                "count": len(findings)
            }
            return [types.TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]
        
        else:
            raise ValueError(f"Unknown tool: {name}")
    
    except Exception as e:
        return [types.TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": str(e),
                "tool": name
            })
        )]


async def async_main():
    """Run MCP server (async)."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="ares-mcp-server",
                server_version="1.0.1"
            )
        )


def main():
    """Entry point for MCP server (sync wrapper)."""
    import asyncio
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
