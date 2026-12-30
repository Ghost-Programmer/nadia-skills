---
name: facebook
description: Manages Facebook Pages, publishes posts and media updates, inspects page insights/comments, and monitors public page activity through Nadia's connected Composio MCP server (`Composio`).
---

# Facebook via Composio MCP Skill (`FacebookSkill`)

## 1. Purpose

Use this skill to inspect Facebook Pages, read posts/comments/insights, and publish approved social updates or article links via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover Facebook Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "facebook page create post get posts comments insights"}]})`.
2. **Verify Connection**:
   - If the `facebook` toolkit is not connected, call `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `facebook` and share the OAuth connection link with the user.
3. **Execute Action**:
   - Invoke the discovered `FACEBOOK_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Publishing Guardrail**: Confirm post copy, target Page ID, and media attachments before publishing unless explicitly authorized to post immediately.

## 3. Role-Specific Guidance

- **Personal Assistant**: Summarize Page engagement/messages and draft community updates.
- **Researcher**: Extract public organizational announcements and event updates for research dossiers.
- **Journalist**: Syndicate breaking news and WordPress articles to Facebook Pages with tailored headlines and summaries.
