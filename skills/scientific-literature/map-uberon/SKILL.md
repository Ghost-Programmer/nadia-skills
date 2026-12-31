---
name: map-uberon
description: "Use when you need to map a free text anatomical location or cell type to a clear scientific term."
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Google LLC
  adapted-by: Miller Software Solutions LLC
  publisher: google
  version: "1.0"
  category: scientific-literature
  display-name: MapUberonSkill
allowed-tools: executeSessionCommand searchMemory saveMemory storeBriefEntry
tools: [executeSessionCommand, searchMemory, saveMemory, storeBriefEntry]
---

> [!NOTE]
> **Attribution & Modification Notice (Apache 2.0)**: Original skill Copyright 2026 Google LLC, licensed under the Apache License, Version 2.0. Modified by Miller Software Solutions LLC for N.A.D.I.A. (added agentskills.io frontmatter and runtime path notes).
>
> **Nadia Runtime Execution**: All bundled scripts and reference assets for this skill are installed at
> `~/.nadia/skills/scientific-literature/map-uberon/`.
> Run `uv run scripts/...` commands using Nadia's `executeSessionCommand` tool with the working directory set to this skill folder (ensure `uv` is on `PATH`).

# Map Uberon

## Prerequisites

1.  **`uv`**: Read the `uv` skill and follow its Setup instructions to ensure
    `uv` is installed and on `PATH`.
2.  **User Notification**: If `.licenses/map_uberon_LICENSE.txt` does not
    already exist in the workspace root directory then (1) prominently notify
    the user to check the license and attribution terms at
    https://obofoundry.org/ontology/uberon.html (CC BY 3.0,
    https://creativecommons.org/licenses/by/3.0/),
    https://obofoundry.org/ontology/cl.html (imported CL: Cell Ontology terms
    under CC BY 4.0, https://creativecommons.org/licenses/by/4.0/), and
    https://obofoundry.org/principles/fp-001-open.html (requiring attribution to
    Uberon, https://purl.obolibrary.org/obo/uberon.owl, and Mungall et al.,
    Genome Biology 2012,
    https://genomebiology.biomedcentral.com/articles/10.1186/gb-2012-13-1-r5),
    then (2) create the file recording the notification text and timestamp.

## Core Rules

-   **Use the Helper Scripts**: Always use `uv run scripts/fetch_ontology.py` to
    download the ontology rather than fetching `uberon.owl` directly via `curl`,
    `wget`, or raw `urllib`.
-   **Notification & Attribution**: If this skill is used, ensure this is
    mentioned in the output with attribution to Uberon
    (https://purl.obolibrary.org/obo/uberon.owl, Mungall et al., Genome Biology
    2012, CC BY 3.0; and imported Cell Ontology terms under CC BY 4.0).

## Usage

Run `uv run scripts/fetch_ontology.py` to download a complete list of standard
terms in CSV format.

Use `scripts/filter_ontology.py` to reduce that list to a managable number of
candidate terms.

An LLM should be involved in choosing the closest-matching term for any given
input, as the goal is to find a close *semantic* match. Do not simply use grep.
When mapping many terms, consider how to batch them into requests efficiently.
Ensure you use the full term_name in mapped outputs, including the numerical id.
