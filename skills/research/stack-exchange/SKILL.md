---
name: stack-exchange
description: Searches Stack Exchange and Stack Overflow questions, accepted answers, tags, and community discussions to resolve technical questions and verify engineering consensus through Nadia's connected Composio MCP server (`Composio`).
---

# Stack Exchange via Composio MCP Skill (`StackExchangeSkill`)

## 1. Purpose

Use this skill to search **Stack Overflow** and the wider **Stack Exchange** network (Server Fault, Super User, Ask Ubuntu, Security, Database Administrators, etc.) for authoritative Q&A, accepted answers, workarounds, and community consensus via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover Stack Exchange Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "stack exchange stack overflow search questions answers tags"}]})`.
2. **Verify Connection**:
   - If authentication is required for the `stackexchange` toolkit, invoke `COMPOSIO_MANAGE_CONNECTIONS` and present the OAuth link to the user.
3. **Query Questions & Answers**:
   - Execute the discovered `STACKEXCHANGE_*` / `STACK_EXCHANGE_*` tool via `COMPOSIO_MULTI_EXECUTE_TOOL` with search keywords, site (e.g., `stackoverflow`, `serverfault`, `security`), tags, and sort order (`votes`, `relevance`, or `activity`).
   - Fetch top-voted and accepted answers for the highest-signal threads.
4. **Synthesize Clearly**:
   - Present the verified answer, key caveats/version notes, and clickable links to the source Stack Exchange threads.
