---
title: Model Context Protocol (MCP)
---

# Model Context Protocol (MCP)

Every agent needs tools, and without a standard, every integration gets written again for every application:
one Postgres tool for the chat assistant, another for the IDE, another for the internal agent. The **Model
Context Protocol (MCP)** is an open protocol, introduced by Anthropic in late 2024, that standardises how
applications expose tools and data to LLM clients. You write an MCP server once and any MCP-compatible client
can use it. Assistants, IDEs and agent frameworks from many vendors now support it.

For a data engineer, MCP is the most likely way you'll be asked to "connect the agent to our data": the
warehouse, the catalog, the orchestrator, the data quality tool.

## Architecture

![The host application runs the LLM and the agent loop, with one MCP client per server. Each client connects to one MCP server over stdio or Streamable HTTP, and each server talks to a real system: the warehouse, the data catalog or the orchestrator](./img/mcp-architecture.excalidraw.svg)

- The **host** is the application the user interacts with. It runs the LLM loop.
- The **client** is the part of the host that speaks MCP to one server.
- The **server** exposes capabilities and talks to the real system with its own credentials.

Messages are JSON-RPC. There are two standard transports:

- **stdio**: the host starts the server as a local process. Simple, used for tools running on a developer's
  machine.
- **Streamable HTTP**: the server runs as a remote service. This is what you deploy for shared, team-wide
  access, and it supports OAuth so each user authenticates as themselves.

## What a server exposes

| Primitive | What it is | Data platform example |
|---|---|---|
| **Tools** | Functions the model can call | `run_query`, `get_lineage`, `list_failed_runs` |
| **Resources** | Read-only data the application can load into context, identified by URI | A table's schema, a dbt model's documentation, a runbook |
| **Prompts** | Reusable prompt templates the user can pick | "Investigate a failed pipeline run" |

Tools are by far the most used. Resources and prompts are useful, but client support for them varies.

## A minimal server

With the official Python SDK, a server with one tool fits in a few lines:

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("analytics-warehouse")

@mcp.tool()
def describe_table(table: str) -> str:
    """Return the columns of a table in the `marts` schema with their types and
    business descriptions. Call this before writing SQL against a table."""
    if not table.startswith("marts."):
        return "Error: only tables in the marts schema are available."
    rows = catalog.get_columns(table)
    return "\n".join(f"{r.name} ({r.type}): {r.description}" for r in rows)

if __name__ == "__main__":
    mcp.run()  # stdio by default
```

The SDK turns the function signature and docstring into the tool's schema and description, so the docstring is
what the model reads. Everything said about [tool design](./04-agents-and-tool-use.md#designing-tools) applies.

## Before writing your own

Many data platform vendors and open-source projects ship MCP servers for their products. Check for an official
one first. Then review it like any dependency that will hold credentials to your data:

- What tools does it expose? Can it write, delete or run arbitrary SQL?
- Whose credentials does it use: a shared service account, or the user's own identity?
- Can you restrict it to specific schemas, projects or read-only operations?
- Who maintains it, and how is it updated?

## Security

An MCP server is an access path to your data that an LLM drives. Plan it like you would plan an API used by an
untrusted client:

- **Identity.** For remote servers, use OAuth so queries run as the actual user, with that user's permissions,
  and show up under their name in audit logs. A shared service account gives every user of the agent the union
  of everyone's access.
- **Least privilege.** Read-only roles, allowlisted schemas, row limits, statement timeouts. See
  [Agents on the data platform](./06-agents-on-the-data-platform.md#guardrails-on-execution).
- **Tool descriptions are part of the prompt.** A malicious or compromised server can put instructions in its
  tool descriptions or results, and the model may follow them. Only connect servers you trust, especially in a
  session that also has access to sensitive data.
- **Pin versions** of third-party servers and review changes before upgrading, as you would for any package
  with production credentials.

More on these risks in [Security and governance](./09-security-and-governance.md).
