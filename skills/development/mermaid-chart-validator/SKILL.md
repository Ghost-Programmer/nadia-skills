---
name: mermaid-chart-validator
description: Validates, lints, repairs, and previews Mermaid diagrams (flowcharts, sequence, class, state, ER, Gantt, architecture) using the Mermaid Chart integration on Nadia's connected Composio MCP server (`Composio`).
---

# Mermaid Chart Validator via Composio MCP Skill (`MermaidChartValidatorSkill`)

## 1. Purpose

Use this skill whenever generating, editing, or reviewing Mermaid diagram code (in Markdown documents, Architectural Design Documents, Whiteboards, or chat replies) to guarantee valid Mermaid syntax before presenting or saving the diagram.

## 2. Standard Composio MCP Workflow

1. **Discover Mermaid Chart Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "mermaid chart validate syntax render diagram"}]})`.
   - Inspect the returned `MERMAID*` tool slugs and required input schema (typically diagram code string and optional diagram type or format).
2. **Verify Connection (If Needed)**:
   - If the Mermaid Chart toolkit requires authentication in Composio, call `COMPOSIO_MANAGE_CONNECTIONS` for the Mermaid Chart toolkit slug and share the OAuth / API-key sign-in URL with the user.
3. **Validate the Mermaid Diagram**:
   - Pass the raw Mermaid source (without outer ```` ```mermaid ```` fences unless the tool schema expects them) to `COMPOSIO_MULTI_EXECUTE_TOOL` using the discovered validation/render tool slug.
4. **Iterative Repair Loop (Up to 3 Passes)**:
   - If validation reports a syntax or parse error:
     1. Read the exact line number, unexpected token, and parser message returned by Mermaid Chart.
     2. Fix common syntax pitfalls:
        - Quote node labels containing parentheses, brackets, colons, quotes, or special characters (e.g., `A["Service (v2)"]` instead of `A[Service (v2)]`).
        - Avoid raw HTML tags (`<br>`, `<b>`) inside labels when plain text or `\n` is expected.
        - Ensure valid diagram header (`flowchart TD`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`, `gantt`, `xychart-beta`).
        - Escape or simplify unquoted participant/subgraph IDs containing spaces or reserved keywords (`end`, `subgraph`, `class`).
     3. Re-validate through Composio Mermaid Chart until validation passes cleanly.
5. **Deliver Verified Output**:
   - Return the validated Mermaid code block (and any rendered preview link/image returned by Mermaid Chart) along with a brief confirmation that syntax validation passed.
