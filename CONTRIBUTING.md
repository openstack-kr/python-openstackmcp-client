==============================
Contributing to OpenStack MCP Client
==============================

About the Project
==================

OpenStack MCP Client is a project that provides a client interface for interacting with OpenStack MCP Servers through the Model Context Protocol (MCP), enabling LLM-powered management of OpenStack resources via natural language conversations.

How to Contribute
=================

First, thank you for reading this document to contribute to our OpenStack MCP Client project. The following content explains the guidelines for contributing to our project, how to set up the development environment, and coding style guidelines.

PR Guidelines
=============

Issue Report
------------

Before submitting code for new features (and this also applies to some complex bug fixes), please first raise a **Feature request** or **Bug report**.

Review Process
--------------

- This project currently uses main and develop branches as the base. PRs to the main branch are restricted to the develop branch.
- All patches must be first merged into the develop branch and require approval from at least 2 code reviewers to be merged into develop.

Commit Message
--------------

We use the `Conventional Commits <https://www.conventionalcommits.org/en/v1.0.0/>`_ convention for writing commit messages.

Format::

    <type>[optional scope]: <description>
    [optional body]
    [optional footer(s)]

**Example**::

    feat(cli): implement interactive chat interface

    Add interactive CLI chat interface for MCP client with Claude API integration
    and tool use loop for executing MCP server tools.

    - Add CLI class with async chat functionality
    - Implement tool discovery and execution loop
    - Add conversation history management
    - Integrate Claude API for natural language processing

    Closes #123

Development Environment
=======================

The following content is a guide for contributors to set up a development environment in their local environment.

Prerequisites
=============

- This project uses uv to manage Python packages. Please set up an environment where you can use uv in your local environment for development environment setup. `Reference <https://docs.astral.sh/uv/getting-started/installation/>`_
- We use ``python3.10`` as the default version. This is to ensure compatibility with other OpenStack projects.

UV Package Build
----------------

.. code-block:: bash

    uv sync --all-groups

Pre-commit
----------

Code style is managed uniformly through ruff. We recommend setting up pre-commit hooks so that auto-formatting is applied at the commit stage.

.. code-block:: bash

    pre-commit install

Testing
=======

Unit Tests
----------

All patches related to feature additions must implement unit test code. This project uses Pytest as the testing library with async support via pytest-asyncio. If the project has been built successfully, you can run tests with the following command:

.. code-block:: bash

    uv run pytest

**Note**: This project uses asynchronous code extensively for MCP client operations, so test functions should be written as async functions when testing async components.

Code Style
==========

We use ruff for code formatting and linting. The configuration is defined in ``pyproject.toml``.

Format code::

    uv run ruff format

Check and fix code issues::

    uv run ruff check --fix

Architecture Overview
=====================

The MCP Client follows this architecture:

.. code-block:: text

    User Input
        ↓
    Horizon Chat Plugin
        ↓
    Claude API ← → MCP Client (client.py)
                        ↓
                MCP Server (FastMCP)
                        ↓
                OpenStack API

Key Components
==============

- **Horizon Chat Plugin**: Web-based chat interface integrated with OpenStack Horizon dashboard
- **MCPClient**: Wrapper for FastMCP Client handling server communication
- **Config**: Environment-based configuration management
- **Tool Use Loop**: Iterative process of LLM requesting tools and executing them

Development Guidelines
======================

Async Programming
-----------------

This project uses async/await extensively for:
- MCP server communication
- Claude API interactions
- User input handling
- Concurrent tool execution

When adding new features, ensure proper async/await usage and consider using ``asyncio.gather()`` for concurrent operations.

Error Handling
--------------

Implement comprehensive error handling for:
- Network connectivity issues
- MCP server communication failures
- Claude API rate limits and errors
- Invalid user input

Configuration
-------------

Use environment variables for configuration:
- ``MCP_SERVER_CONNECTION``: MCP server endpoint
- ``CLAUDE_API_KEY``: Claude API key
- ``CLAUDE_MODEL``: Claude model to use

Testing Async Code
------------------

When writing tests for async functions, use the ``async def`` syntax and ensure proper test isolation:

.. code-block:: python

    async def test_mcp_client_connection():
        """Test MCP client connection and tool discovery."""
        async with MCPClient("http://localhost:8000/mcp") as client:
            tools = await client.discover_tools()
            assert len(tools) > 0
