FROM python:3.10-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml README_MCP.md ./
COPY mcp_server/ ./mcp_server/

# Install dependencies
RUN pip install --no-cache-dir -e .

# Expose port 8000 for MCP server
EXPOSE 8000

# Run MCP server
CMD ["python", "-m", "mcp_server"]
