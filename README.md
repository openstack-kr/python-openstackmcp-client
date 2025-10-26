# OpenStack MCP Client

MCP Client PoC for testing OpenStack MCP Server connection.

## Purpose

- **PoC Goal**: Verify MCP Client ↔ MCP Server communication before Horizon plugin integration
- **Scope**: Terminal-based testing for MCP protocol (Tools discovery and execution)
- **Focus**: Identify improvements needed for both MCP Client and Server

## What's Implemented

### MCP Protocol Features
- ✅ **Tools Discovery** (`list_tools`)
- ✅ **Tools Execution** (`call_tool`)
- ✅ **HTTP and stdio transports** (connection string format determines transport)

### Integration
- ✅ **Claude API** integration for natural language processing
- ✅ **Tool Use Loop** for multi-step conversations

### Not Implemented (Future)
- ❌ Prompts (`list_prompts`, `get_prompt`)
- ❌ Resources (`list_resources`, `read_resource`)
- ❌ Sampling (using Claude API directly instead)

## Quick Start

### 1. Install

```bash
# Install package
pip install -e .

# Or with uv
uv pip install -e .
```

### 2. Configure

```bash
# Required
export CLAUDE_API_KEY=sk-ant-api03-...

# Optional (defaults shown)
export MCP_SERVER_CONNECTION=http://localhost:8000/mcp
export CLAUDE_MODEL=claude-3-5-sonnet-20241022
```

### 3. Run

**Option A: HTTP Transport (Production)**

```bash
# Terminal 1: Start MCP Server
cd /path/to/python-openstackmcp-server
export TRANSPORT=streamable-http
python -m openstack_mcp_server
# → Server running on http://localhost:8000/mcp

# Terminal 2: Start Client
cd /path/to/python-openstackmcp-client
export CLAUDE_API_KEY=sk-ant-...
export MCP_SERVER_CONNECTION=http://localhost:8000/mcp
openstack-mcp-client
# or: python -m openstack_mcp_client
```

**Option B: stdio Transport (Development/Testing)**

```bash
# Client automatically starts server as subprocess
export CLAUDE_API_KEY=sk-ant-...
export MCP_SERVER_CONNECTION="python -m openstack_mcp_server"
openstack-mcp-client

# Or specify custom server path
export MCP_SERVER_CONNECTION="/path/to/python-openstackmcp-server"
openstack-mcp-client
```

## Architecture

```
User Input
    ↓
Terminal UI (ui/terminal.py)
    ↓
ClaudeSampler (sampling/claude.py)
    ↓
Claude API ← → FastMCP Client
                    ↓
            MCP Server (FastMCP)
                    ↓
            OpenStack API
```

### Key Components

- **`sampling/claude.py`**: Claude sampling implementation
  - `ClaudeSampler.sample()`: Main MCP sampling loop
  - Tool discovery and execution via FastMCP Client
  - Conversation history management

- **`ui/terminal.py`**: Terminal interface (PoC only)
  - User interaction
  - Configuration management
  - Will be replaced with Horizon integration

- **`config.py`**: Configuration (environment variables)

## Verification Checklist

- [x] Connect to MCP Server (HTTP/stdio)
- [x] Discover tools from MCP Server
- [x] Execute tools via MCP
- [x] Claude selects appropriate tools
- [x] Tool results returned to Claude
- [x] Natural language response generation

## Example Usage

```python
from openstack_mcp_client.sampling.claude import ClaudeSampler

# Initialize sampler
sampler = ClaudeSampler(
    mcp_connection="http://localhost:8000/mcp",
    claude_api_key="sk-ant-...",
    claude_model="claude-sonnet-4-5-20250929",
    max_tokens=1024,
    mcp_timeout=30.0,
)

# Request completion
response = await sampler.sample("List all OpenStack servers")
print(response)
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev,test]"

# Run pre-commit hooks
pre-commit install
pre-commit run --all-files

# Run tests
pytest
```

## Extensibility

This implementation is designed for easy extension:

- **Add other AI models**: Create new sampler classes in `sampling/` directory
- **Add Prompts support**: Extend MCP client usage in `sampling/claude.py`
- **Add Resources support**: Extend MCP client usage in `sampling/claude.py`
- **Horizon Integration**: Reuse `ClaudeSampler` class in Django views

## Dependencies

- `fastmcp` - MCP Client library (same as server)
- `anthropic` - Claude API
- `python-dotenv` - Environment configuration

Total: **3 core dependencies**

## License

Apache 2.0
