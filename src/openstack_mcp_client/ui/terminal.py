import asyncio
import logging

from openstack_mcp_client import config
from openstack_mcp_client.sampling.claude import ClaudeSampler


logger = logging.getLogger(__name__)


def run_terminal_interface():
    """
    Terminal interface for PoC testing.

    This function is for PoC only and will be removed when integrating
    with Horizon. The ClaudeSampler class will be reused in Horizon views.
    """

    async def terminal_loop():
        """Terminal I/O loop."""
        print("==========================================================")
        print("OpenStack MCP Client - Terminal Interface")
        print("==========================================================")
        print(f"MCP Server: {config.MCP_SERVER_CONNECTION}")
        print(f"Claude Model: {config.CLAUDE_MODEL}")
        print("\"Ctrl+C\" to exit\n")
        print("==========================================================")

        # Initialize sampler with config values
        sampler = ClaudeSampler(
            mcp_connection=config.MCP_SERVER_CONNECTION,
            claude_api_key=config.CLAUDE_API_KEY,
            claude_model=config.CLAUDE_MODEL,
            max_tokens=config.CLAUDE_MAX_TOKENS,
            mcp_timeout=config.MCP_CLIENT_TIMEOUT,
        )

        try:
            # Connect to MCP server once (connection reused for all queries)
            await sampler.connect()

            while True:
                try:
                    user_input = input("INPUT >>> ").strip()

                    # Django view will call this method!!
                    response = await sampler.sample(user_input)
                    print(f"\nLLM RESPONSE: {response}\n")

                except KeyboardInterrupt:
                    print("\n\nThank you!")
                    break
                except Exception as e:
                    print(f"\nERROR: {e}\n")

        finally:
            # Clean up MCP connection
            await sampler.cleanup()

    asyncio.run(terminal_loop())