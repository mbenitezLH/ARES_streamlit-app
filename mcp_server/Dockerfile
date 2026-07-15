FROM python:3.10-slim

WORKDIR /app

# Copy project configuration
COPY pyproject.toml README.md ./

# Copy mcp_server package (we're building FROM mcp_server/ directory, so copy as package)
COPY server.py __init__.py __main__.py ./mcp_server/
COPY parsers/ ./mcp_server/parsers/
COPY generators/ ./mcp_server/generators/
COPY schemas/ ./mcp_server/schemas/

# Install dependencies (with trusted-host for corporate SSL inspection)
RUN pip install --no-cache-dir --trusted-host pypi.org --trusted-host files.pythonhosted.org -e .

# Expose port 8000 for MCP server
EXPOSE 8000

# Run MCP server
CMD ["python", "-m", "mcp_server"]
