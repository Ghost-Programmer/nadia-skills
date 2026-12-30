---
name: composio
description: Discovers, authenticates, and executes 1,000+ third-party SaaS and productivity app integrations (including Foursquare, Notion, GitHub, Slack, Linear, HubSpot, Google Workspace, and more) through Nadia's connected Composio MCP server (`https://connect.composio.dev/mcp`).
---

# Composio MCP Integration Skill (`ComposioSkill`)

## 1. Purpose

Use this skill whenever the user asks to interact with external third-party apps or services connected through **Composio** (configured in `~/.nadia/mcp_config.json` as the `Composio` HTTP MCP server at `https://connect.composio.dev/mcp`).

## 2. Available Nadia MCP Tools

- `listMcpServers()` — Verify that the `Composio` MCP server is connected and enabled.
- `listMcpServerTools(serverName: "Composio")` — Inspect available meta-tools exposed by Composio (typically `COMPOSIO_SEARCH_TOOLS`, `COMPOSIO_MULTI_EXECUTE_TOOL`, `COMPOSIO_MANAGE_CONNECTIONS`, `COMPOSIO_GET_TOOL_SCHEMAS`, etc.).
- `callMcpServerTool(serverName: "Composio", toolName: "<tool>", arguments: {...})` — Invoke any Composio meta-tool or toolkit action.

## 3. Standard Execution Workflow

1. **Discover Matching Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "<user intent, e.g. search nearby restaurants on Foursquare>"}]})`.
   - Inspect the returned tool slugs, required parameters, and connection status (`active_connection`).
2. **Verify or Initiate App Connection (If Needed)**:
   - If the required toolkit is not yet connected, call `COMPOSIO_MANAGE_CONNECTIONS` with the toolkit slug (e.g., `foursquare`) to obtain an OAuth / API-key connection link.
   - Present the authorization link clearly to the user and wait for them to complete sign-in before retrying.
3. **Execute Action(s)**:
   - Call `COMPOSIO_MULTI_EXECUTE_TOOL` with the discovered `tool_slug` and validated `arguments`.
   - Always confirm before performing destructive or irreversible external writes (deleting records, sending external messages/bookings).
4. **Synthesize Cleanly**:
   - Summarize the returned data in polished Markdown and save recurring user preferences or favorite accounts in memory via `saveMemory`.
