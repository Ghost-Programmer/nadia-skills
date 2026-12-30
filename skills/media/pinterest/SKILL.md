---
name: pinterest
description: Creates and organizes Pinterest boards and pins, searches visual inspiration and trends, and retrieves pin analytics through Nadia's connected Composio MCP server (`Composio`).
---

# Pinterest via Composio MCP Skill (`PinterestSkill`)

## 1. Purpose

Use this skill to browse Pinterest boards, search visual pins and ideas, retrieve pin performance metrics, and create pins/boards via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover Pinterest Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "pinterest list boards create pin search pins analytics"}]})`.
2. **Verify Connection**:
   - If the `pinterest` toolkit is not connected, call `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `pinterest` and share the OAuth sign-in link with the user.
3. **Execute Action**:
   - Invoke the discovered `PINTEREST_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Publishing Guardrail**: Confirm target board, pin title, description, destination link, and image URL before creating public pins unless explicitly instructed.

## 3. Role-Specific Guidance

- **Personal Assistant**: Curate travel, event, gift, or design inspiration boards and organize saved pins.
- **Researcher**: Collect visual references, infographics, and trend boards for research reports.
- **Journalist**: Pin article feature images and infographics from `@Graphic Artist` with SEO-friendly titles and links back to WordPress stories.
