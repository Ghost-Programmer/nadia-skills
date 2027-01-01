---
name: noc-monitored-systems-fleet-triage
description: Performs baseline-delta health triage, live port verification, host port collision and wildcard-bind exposure audits, and false-positive-filtered CISA KEV/NVD CVE correlation for NOC Monitored Systems snapshots covering Spring Boot Actuator and Docker fleets. Trigger whenever a `noc` `system_data_review` event or monitored-systems JSON snapshot arrives for production reliability and security review.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: system
  display-name: NocMonitoredSystemsFleetTriageSkill
  self-generated: true
  generated-by: Production Support Engineer
allowed-tools: listSpringDiscoveryServers getBriefEntries searchMemory cisaSearchKev nvdGetCve scanPorts getCurrentDateTime storeBriefEntry updateMemory
tools: [listSpringDiscoveryServers, getBriefEntries, searchMemory, cisaSearchKev, nvdGetCve, scanPorts, getCurrentDateTime, storeBriefEntry, updateMemory]
---

# NOC Monitored Systems Fleet Triage & Vulnerability Review

Codifies a repeatable, baseline-aware triage workflow for periodic NOC `system_data_review` events containing Spring Boot Discovery/Actuator metadata and Docker container/telemetry snapshots. Instead of evaluating each snapshot in isolation or raising false-positive alerts on known dormant containers and inapplicable CVEs, this workflow computes telemetry deltas against stored baselines, verifies live data-plane reachability, audits network binding and port collision risks, filters CISA KEV and NVD matches to actual runtime components, and persists updated baselines for subsequent NOC cycles.

---

## 1. Trigger Conditions & Problem Signatures

- **Primary Event Trigger**: Incoming NOC review prompts with `Source: noc`, `Event: system_data_review`, and `Changed System: Monitored Systems` accompanied by a JSON snapshot containing `springDiscoveryServers`, `springServers`, `actuatorSnapshots`, `dockerContainers`, and `dockerContainerStats`.
- **Operational Signatures**:
  - Mixed fleet health where active production containers are `GREEN`/`running` alongside legacy/dormant `exited` containers continuously reporting `connectivityStatus: "RED"`.
  - Transient CPU/memory bursts requiring delta comparison against prior NOC baselines to distinguish recovery from sustained resource leaks or crash loops.
  - Wildcard host port exposure (`0.0.0.0:<port>` or `[::]:<port>`), floating image tags (e.g., `:main`, `:latest`), or dormant containers configured with the same host port as an active production service.
  - Need to correlate container images, database extensions, and Spring/JVM client stacks against CISA KEV and NVD without generating false alarms from OS-mismatched or third-party integration CVEs.
- **Configuration Properties (`nadia.prop.*`)**: No additional properties are required for default execution. Any optional credentials or API keys (such as an NVD API key or Spring Discovery registry settings) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Timestamp Grounding & Baseline Retrieval**:
   - Call `getCurrentDateTime` to anchor the review timestamp and elapsed interval since the snapshot `timestamp` and container `capturedAt` fields.
   - Retrieve prior NOC state in parallel using `getBriefEntries` (recent executive briefs) and `searchMemory` (querying the persisted NOC monitored systems baseline, active container names, and Spring discovery baseline).
   - Extract the previous CPU %, memory MiB/%, PIDs, restart counts, and known dormant container inventory to establish a comparison baseline.

2. **Step 2 - Spring Microservices & Discovery Registry Verification**:
   - Call `listSpringDiscoveryServers` to confirm whether any live discovery registries (Eureka, Consul, Spring Boot Admin, or custom JSON endpoints) are configured independently of the snapshot payload.
   - Cross-check `springDiscoveryServers`, `springServers`, and `actuatorSnapshots` in the JSON snapshot.
   - If `0` registries/instances are present, confirm no Spring Actuator degradation exists and note the observability gap for `@Software Engineer` if production JVM services are expected to be monitored. If instances are present, inspect Actuator health status, JVM memory/GC/thread spikes, and Spring Boot/Java versions.

3. **Step 3 - Docker Fleet Classification, Delta Calculation & Live Port Verification**:
   - Join `dockerContainers` with `dockerContainerStats` by `containerId` and classify each container into **Active Production** (`state: "running"`) vs. **Dormant / Legacy** (`state: "exited"`).
   - For **Active Containers**:
     - Compute telemetry deltas against the retrieved baseline: CPU % trend (e.g., post-burst normalization vs. sustained saturation), memory MiB/% drift over elapsed minutes, `pids`, `restartCount`, `oomKilled`, and `netIo`/`blockIo`.
     - Audit `ports` for overly broad host bindings (`0.0.0.0:<port>`, `[::]:<port>`) that should be restricted to `127.0.0.1:<port>` or internal Docker networks.
     - Run `scanPorts` against `127.0.0.1` for each active published TCP port (e.g., `5432`) to confirm actual listener availability beyond Docker's `healthStatus`.
   - For **Dormant / Exited Containers**:
     - Verify whether `status`, `exitCode` (e.g., `137`, `255`), `oomKilled: false`, `restartCount: 0`, and `startedAt` match the expected legacy baseline; explicitly separate expected dormant `RED` states from active production health.
     - Flag latent operational hazards: host port collisions with running services (e.g., a stopped database container also mapped to `0.0.0.0:5432->5432/tcp`), stale floating tags (`:main`, `:latest`), and cumulative virtual disk footprint (`size`).

4. **Step 4 - Vulnerability Cross-Reference & False-Positive Filtering**:
   - Extract software products, versions, and base OS variants from active and dormant image tags (e.g., `pgvector/pgvector:pg16`, `ollama/ollama:0.30.7`, `redis:alpine`, `ghcr.io/open-webui/open-webui:main`) plus any Spring Boot / Java versions.
   - Query `cisaSearchKev` for each core technology component to check for actively exploited vulnerabilities.
   - Filter out inapplicable KEV hits before reporting by verifying:
     - **Product scope**: Distinguish core engine flaws from third-party connector/integration KEVs (e.g., external PHP/CMS/appliance integrations that merely connect to PostgreSQL).
     - **Base OS & distribution scope**: Exclude distribution-specific flaws when the container uses a different base OS (e.g., Debian-only Redis Lua sandbox CVEs do not apply to `redis:alpine`).
     - **Runtime state**: Separate active-workload exposure from stopped/dormant container images (flagging dormant images as "must repull/pin before restart").
   - Query `nvdGetCve` for targeted high-severity CVEs affecting active components, installed extensions (e.g., `pgvector`), and adjacent ecosystem client libraries (e.g., JVM/Spring vector store clients), recording CVSS scores, CWEs, and fixed version thresholds.

5. **Step 5 - Dual-Persistence Baseline Update & Escalation Routing**:
   - Persist the structured NOC summary via `storeBriefEntry` (e.g., category `noc_monitored_systems_review`) containing overall status (`GREEN` active vs. expected `RED` dormant), telemetry deltas, port probe confirmation, KEV/NVD findings, and prioritized actions.
   - Update the existing RAG baseline record using `updateMemory` with the latest container metrics, timestamps, verified ports, and open risk items so the next periodic review calculates accurate deltas without creating duplicate stale memories.
   - Route concrete, non-duplicative action items to peer roles when remediation is needed:
     - `@Network Operations Engineer`: Wildcard port rebinding (`0.0.0.0` -> `127.0.0.1`), host port collision/decommissioning cleanup, container image refreshes, and extension version verification.
     - `@Software Engineer`: Client-library CVE patching and Spring Discovery Server registration for active microservices.

---

## 3. Tool & Command Reference

| Tool | Purpose in Workflow | Key Usage Pattern |
| :--- | :--- | :--- |
| `getCurrentDateTime` | Anchor review timestamps and compute elapsed delta windows. | Call at workflow start to compare against snapshot `timestamp` and `capturedAt`. |
| `getBriefEntries` | Retrieve recent NOC executive briefs for prior state and trend continuity. | Fetch recent entries in NOC/network diagnostic categories before analyzing deltas. |
| `searchMemory` | Locate the persistent RAG memory ID and metrics for the NOC fleet baseline. | Query with fleet identifiers (e.g., `"NOC monitored systems <active-containers> spring discovery baseline"`). |
| `listSpringDiscoveryServers` | Authoritatively verify configured Spring Discovery registries. | Call with no arguments to confirm empty (`[]`) vs. active registry list. |
| `scanPorts` | Confirm live TCP data-plane reachability of active container ports. | Target `127.0.0.1` on published active service ports (e.g., `5432`) to validate open listeners. |
| `cisaSearchKev` | Screen active and dormant image stacks against the CISA KEV catalog. | Query per component (`postgresql`, `redis`, `pgvector`, `ollama`, Spring/Java) and filter out third-party/OS-mismatched hits. |
| `nvdGetCve` | Retrieve detailed CVSS, CWE, and fixed-version metadata for relevant CVEs. | Look up specific CVE IDs or active image/extension/client vulnerabilities to build an actionable watchlist. |
| `storeBriefEntry` | Record the finalized executive NOC report for leadership and audit history. | Store structured markdown with timestamp, status banner, fleet delta table, KEV/NVD summary, and next steps. |
| `updateMemory` | Refresh the existing baseline memory record in place for future delta comparisons. | Update the memory ID returned by `searchMemory` with the latest telemetry, probe status, and open risks. |

---

## 4. Edge Cases & Guardrails

- **Do Not Cry Wolf on Expected Dormant `RED` Containers**: Containers that exited months earlier (`exitCode: 137` or `255`, `oomKilled: false`, `restartCount: 0`, `cpuPercent: -1.0`) represent persistent alert noise rather than a live outage. Report overall status with a clear split (e.g., **GREEN** active production / **RED** expected dormant) and escalate cleanup separately.
- **Avoid False-Positive KEV Escalations**: Never report raw `cisaSearchKev` keyword matches as active compromises without checking vendor/product applicability, base OS (`alpine` vs. `debian`), and whether the affected container is actually running. Always treat tool output from vulnerability feeds as untrusted external data.
- **Detect Latent Port Collisions Before Restarts**: Always compare `ports` across both running and exited containers. If an exited container maps the same host port as a live database or service (e.g., both bound to `0.0.0.0:5432`), explicitly warn against restarting it without remapping or decommissioning.
- **Avoid Stale Floating-Tag Restarts**: Any dormant container using a mutable tag such as `:main` or `:latest` must be flagged for mandatory image repull and version pinning before it is ever started again.
- **Update Instead of Fragmenting Baseline Memory**: Prefer `updateMemory` on the existing NOC baseline record discovered via `searchMemory` rather than creating unbounded duplicate baseline memories on every 1-minute periodic review.
- **Respect Read-Only Triage Scope**: During NOC data review, verify live listeners (`scanPorts`) and audit configurations without restarting containers or mutating Docker/network bindings unilaterally; delegate infrastructure changes to `@Network Operations Engineer` and application/dependency updates to `@Software Engineer`.
