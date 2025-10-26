import logging
import sys

from openstack_mcp_client import config


# Configure root logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger("openstack-mcp-client")

# Suppress verbose logs from external libraries unless in DEBUG mode
if not config.CLIENT_DEBUG_MODE:
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("mcp").setLevel(logging.WARNING)
    logging.getLogger("anthropic").setLevel(logging.WARNING)


def main():
    """Openstack MCP Client main entry point."""
    # Import here to avoid circular imports
    from openstack_mcp_client.ui.terminal import run_terminal_interface

    run_terminal_interface()


if __name__ == "__main__":
    main()