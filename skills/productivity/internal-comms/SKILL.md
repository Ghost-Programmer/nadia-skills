---
name: internal-comms
description: "A set of resources to help me write all kinds of internal communications, using the formats that my company likes to use. Claude should use this skill whenever asked to write some sort of internal communications (status reports, leadership updates, 3P updates, company newsletters, FAQs, incident reports, project updates, etc.)."
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Anthropic, PBC
  adapted-by: Miller Software Solutions LLC
  publisher: anthropic
  version: "1.0"
  category: productivity
  display-name: InternalCommsSkill
allowed-tools: executeSessionCommand searchMemory saveMemory storeBriefEntry
tools: [executeSessionCommand, searchMemory, saveMemory, storeBriefEntry]
---

> [!NOTE]
> **Attribution & Modification Notice (Apache 2.0)**: Original skill Copyright Anthropic, PBC, licensed under the Apache License, Version 2.0. Modified by Miller Software Solutions LLC for N.A.D.I.A. (added agentskills.io frontmatter and runtime path notes).
>
> **Nadia Runtime Execution**: Bundled scripts and reference assets (if any) are installed at `~/.nadia/skills/productivity/internal-comms/`. Execute CLI commands via Nadia's `executeSessionCommand` tool.

## When to use this skill
To write internal communications, use this skill for:
- 3P updates (Progress, Plans, Problems)
- Company newsletters
- FAQ responses
- Status reports
- Leadership updates
- Project updates
- Incident reports

## How to use this skill

To write any internal communication:

1. **Identify the communication type** from the request
2. **Load the appropriate guideline file** from the `examples/` directory:
    - `examples/3p-updates.md` - For Progress/Plans/Problems team updates
    - `examples/company-newsletter.md` - For company-wide newsletters
    - `examples/faq-answers.md` - For answering frequently asked questions
    - `examples/general-comms.md` - For anything else that doesn't explicitly match one of the above
3. **Follow the specific instructions** in that file for formatting, tone, and content gathering

If the communication type doesn't match any existing guideline, ask for clarification or more context about the desired format.

## Keywords
3P updates, company newsletter, company comms, weekly update, faqs, common questions, updates, internal comms
