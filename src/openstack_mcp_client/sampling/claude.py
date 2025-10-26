import asyncio
import logging

from contextlib import AsyncExitStack

from anthropic import Anthropic
from fastmcp import Client


logger = logging.getLogger(__name__)


class ClaudeSampler:
    """
    LLM sampling through Claude API.

    Reusable in Horizon - this will be called from Django views.
    """

    def __init__(
        self,
        mcp_connection: str,
        claude_api_key: str,
        claude_model: str,
        max_tokens: int = 1024,
        mcp_timeout: float = 30.0,
    ):
        """
        Initialize Claude sampler.

        :param mcp_connection: MCP server connection string
        :param claude_api_key: Claude API key
        :param claude_model: Claude model name
        :param max_tokens: Maximum tokens for Claude response (default: 1024)
        :param mcp_timeout: MCP client timeout in seconds (default: 30.0)
        """
        self.mcp_connection = mcp_connection
        self.claude_api_key = claude_api_key
        self.claude_model = claude_model
        self.max_tokens = max_tokens
        self.mcp_timeout = mcp_timeout

        self.claude = Anthropic(api_key=self.claude_api_key)
        self.conversation_history = []

        # Connection management
        self.exit_stack = AsyncExitStack()
        self.mcp: Client | None = None

    async def connect(self):
        """
        Connect to MCP server.

        Call this once before using sample().
        Connection is reused across multiple sample() calls.
        """
        if self.mcp is not None:
            logger.warning("Already connected to MCP server")
            return

        logger.info(f"Connecting to MCP server: {self.mcp_connection}")
        self.mcp = await self.exit_stack.enter_async_context(
            Client(self.mcp_connection)
        )
        logger.info("Connected to MCP server")

    async def cleanup(self):
        """
        Clean up resources and close MCP connection.

        Call this when done using the sampler.
        """
        logger.info("Cleaning up MCP connection")
        await self.exit_stack.aclose()
        self.mcp = None

    async def sample(self, message: str) -> str:
        """
        Request LLM completion (MCP sampling).

        This method handles the full sampling cycle:
        1. Discover tools from MCP Server
        2. Request Claude completion with tools
        3. Execute tool use loop (parallel tool execution)
        4. Return final response

        :param message: User message to process
        :return: Natural language response from Claude
        """
        if self.mcp is None:
            raise RuntimeError("Not connected to MCP server. Call connect() first.")

        # Discover tools from MCP Server (cached after first call)
        raw_tools = await self.mcp.list_tools()

        # Claude expects "input_schema", not "parameters"
        tools = []
        for tool in raw_tools:
            tools.append({
                "name": getattr(tool, "name", None),
                "description": getattr(tool, "description", ""),
                "input_schema": getattr(tool, "input_schema", None)
                    or getattr(tool, "parameters", None)
                    or {"type": "object"},
            })

        # Add user message to conversation history
        self.conversation_history.append(
            {"role": "user", "content": message}
        )

        # Call Claude API with converted tools
        response = self.claude.messages.create(
            model=self.claude_model,
            max_tokens=self.max_tokens,
            tools=tools,
            messages=self.conversation_history,
            stream=False,
        )

        # Add user message to conversation history
        self.conversation_history.append(
            {"role": "user", "content": message}
        )

        # Call Claude API with tools
        response = self.claude.messages.create(
            model=self.claude_model,
            max_tokens=self.max_tokens,
            tools=tools,
            messages=self.conversation_history,
            stream=False, # Changes may be required.
        )

        # Tool use loop
        while response.stop_reason == "tool_use":
            logger.info("Claude requested tool use")

            # Add assistant response to history
            self.conversation_history.append(
                {"role": "assistant", "content": response.content}
            )

            # Collect all tool calls
            tool_calls = [
                content for content in response.content
                if content.type == "tool_use"
            ]

            if not tool_calls:
                break

            logger.info(f"Executing {len(tool_calls)} tools in parallel")

            # Execute all tools in parallel
            results = await asyncio.gather(
                *[
                    self.mcp.call_tool(tc.name, tc.input)
                    for tc in tool_calls
                ]
            )

            # Build tool results with UTF-8 error handling
            tool_results = []
            for i, tool_call in enumerate(tool_calls):
                logger.info(f"Tool executed: {tool_call.name}")
                result_obj = results[i]

                # FastMCP 2.x: CallToolResult
                if getattr(result_obj, "is_error", False):
                    result_str = f"Error: {result_obj.content[0].text}"
                elif getattr(result_obj, "data", None) is not None:
                    result_str = str(result_obj.data)
                elif getattr(result_obj, "content", None):
                    result_str = str(result_obj.content[0].text)
                else:
                    result_str = str(result_obj)

                result_str = result_str.encode("utf-8", errors="replace").decode("utf-8")

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": tool_call.id,
                        "content": result_str,
                    }
                )

            # Add tool results to history
            self.conversation_history.append(
                {"role": "user", "content": tool_results}
            )

            # Call Claude again with tool results
            response = self.claude.messages.create(
                model=self.claude_model,
                max_tokens=self.max_tokens,
                tools=tools,
                messages=self.conversation_history,
                stream=False,
            )

        # Save final response and return
        self.conversation_history.append(
            {"role": "assistant", "content": response.content}
        )

        return response.content[0].text