import os

from pathlib import Path


# MCP Server configuration
# Connection string format determines transport:
# - HTTP: "http://localhost:8000/mcp" (production)
# - stdio: "python -m openstack_mcp_server" (development/testing)
MCP_SERVER_CONNECTION: str = os.environ.get(
    "MCP_SERVER_CONNECTION", "http://localhost:8000/mcp"
)

# MCP Client timeout (seconds)
MCP_CLIENT_TIMEOUT: float = float(os.environ.get("MCP_CLIENT_TIMEOUT", "30.0"))

# Claude API configuration
CLAUDE_API_KEY: str = os.environ.get("CLAUDE_API_KEY", "")
CLAUDE_MODEL: str = os.environ.get(
    "CLAUDE_MODEL", "claude-sonnet-4-5-20250929"
)
CLAUDE_MAX_TOKENS: int = int(os.environ.get("CLAUDE_MAX_TOKENS", "1024"))

# Client configuration
CLIENT_DEBUG_MODE: bool = (
    os.environ.get("DEBUG_MODE", "false").lower() == "true"
)

# Application paths
BASE_DIR = Path(__file__).parent.parent.parent
