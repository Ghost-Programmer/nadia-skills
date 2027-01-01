---
name: loopback-port-anomaly-banner-timeout-triage
description: Triages NETWORK PORT ANOMALY DETECTED alerts on loopback (127.0.0.1) when grabBanner times out on client-speaks-first services (such as PostgreSQL on 5432/tcp) by cross-correlating node details, Docker container port bindings, and the database connection registry to verify service authorization and audit interface exposure.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: system
  display-name: LoopbackPortAnomalyBannerTimeoutTriageSkill
  self-generated: true
  generated-by: Network Engineer
allowed-tools: grabBanner getNodeDetails dockerListContainers getDatabaseConnectionsList
tools: [grabBanner, getNodeDetails, dockerListContainers, getDatabaseConnectionsList]
---

# Loopback Port Anomaly & Banner-Timeout Service Authorization Triage

When automated network monitoring flags an unexpected open port on `127.0.0.1` (for example, `5432/tcp`), naive banner grabbing frequently fails with `Timeout reading banner` because binary and client-speaks-first protocols (such as PostgreSQL, Redis, or TLS-wrapped services) do not emit an unsolicited server greeting. This workflow provides a reproducible cross-domain triage procedure that correlates loopback host metadata, local Docker container port mappings, and Nadia's database connection registry to distinguish authorized internal services (false positives) from unauthorized listeners while surfacing network-exposure hardening issues.

---

## 1. Trigger Conditions & Problem Signatures

- Automated or user-initiated **NETWORK PORT ANOMALY DETECTED** alerts targeting loopback (`127.0.0.1` or `::1`), e.g. `Scan found 1 open ports (5432-5432)`.
- Requests to perform banner grabbing and verify service authorization on a local host port.
- `grabBanner` returns `{"banner":"Timeout reading banner", ...}` on a known database, cache, or client-speaks-first service port.
- `getNodeDetails` resolves `127.0.0.1` to a local container-runtime hostname such as `kubernetes.docker.internal`.
- **Configuration Properties (`nadia.prop.*`)**: No custom configuration properties are required by default for these local inspection tools. Any future settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Initial Banner Probe & Loopback Node Verification**:
   - Call `grabBanner` against the flagged host IP and port (e.g., `ip: "127.0.0.1"`, `port: 5432`).
   - Call `getNodeDetails` for the target IP (`127.0.0.1`) to confirm local resolution (`hostname`, e.g., `kubernetes.docker.internal`) and loopback latency (`pingTime`, e.g., `1ms`).
   - If `grabBanner` returns `Timeout reading banner`, do not classify the service as unresponsive or suspicious on that basis alone—evaluate whether the port corresponds to a client-speaks-first protocol (such as PostgreSQL `5432/tcp`, which expects an `SSLRequest` or `StartupMessage` from the client before responding).

2. **Step 2 - Container Port-Binding & Database Registry Cross-Correlation**:
   - Call `dockerListContainers` (including all containers) to inspect active containers and their published host port mappings (`PORTS` column, e.g., `0.0.0.0:5432->5432/tcp, [::]:5432->5432/tcp`).
   - Match the alerted port to the backing container's `CONTAINER ID`, `IMAGE` (e.g., `pgvector/pgvector:pg16`), `NAMES` (e.g., `nadia-postgres`), `CREATED` age, and `STATUS` (e.g., `Up 5 days (healthy)`).
   - For database-associated ports (e.g., `5432`, `3306`, `1433`, `27017`), call `getDatabaseConnectionsList` to determine whether the port belongs to a user-registered external database connection or an internal platform datastore (an empty `[]` result confirms it is not a user-registered connection).

3. **Step 3 - Validation, Authorization Classification & Security Hardening Review**:
   - **Authorization Verdict**: Confirm the port is **Authorized (False Positive)** only when the port maps cleanly to a known, healthy, expected container/service (e.g., `nadia-postgres` running `pgvector/pgvector:pg16`).
   - **Exposure Audit**: Inspect the host bind address in the Docker `PORTS` column. If bound to `0.0.0.0:<port>` or `[::]:<port>` rather than `127.0.0.1:<port>`, flag a hardening recommendation to rebind to `127.0.0.1:<port>:<port>` (or verify host firewall rules block external inbound traffic).
   - **Container Hygiene Audit**: Note any long-exited legacy containers returned by `dockerListContainers` as an optional cleanup recommendation without altering them.
   - Present a structured verification summary table covering Host, Banner Grab result + protocol interpretation, Backing Container, Port Binding scope, and User DB Registry status, followed by actionable security/cleanup recommendations.

---

## 3. Tool & Command Reference

- **`grabBanner`**
  - **Purpose**: Connects to a TCP port to capture an unsolicited service greeting banner.
  - **Key Parameters**: Target IP (e.g., `127.0.0.1`) and port number (e.g., `5432`).
  - **Expected Pattern**: Returns JSON `{ "banner": "...", "port": 5432, "ip": "127.0.0.1" }`. A `"Timeout reading banner"` value is expected behavior for client-speaks-first protocols (e.g., PostgreSQL).

- **`getNodeDetails`**
  - **Purpose**: Resolves hostname, ping latency, and metadata for the alerted host IP.
  - **Key Parameters**: Target IP (`127.0.0.1`).
  - **Expected Pattern**: Returns JSON `{ "ip": "127.0.0.1", "hostname": "kubernetes.docker.internal", "pingTime": "1ms", "extraInfo": "" }`, confirming a local Docker Desktop loopback interface.

- **`dockerListContainers`**
  - **Purpose**: Enumerates local Docker containers, images, health status, and published host-to-container port bindings.
  - **Expected Pattern**: Returns `{ "success": true, "output": "CONTAINER ID   IMAGE ... PORTS   NAMES\n..." }`. Parse the `PORTS` field for `->5432/tcp` (or the alerted port) and inspect whether the host bind interface is `127.0.0.1` or wildcard (`0.0.0.0` / `[::]`).

- **`getDatabaseConnectionsList`**
  - **Purpose**: Lists user-configured database connections registered in Nadia.
  - **Expected Pattern**: Returns a JSON array (`[]` when no user database connections are registered), distinguishing internal system datastores (such as `nadia-postgres`) from user-added database integrations.

---

## 4. Edge Cases & Guardrails

- **Do Not Misinterpret Banner Timeouts as Stealth Malware**: Client-speaks-first protocols (PostgreSQL `5432`, Redis `6379`, HTTP/HTTPS `80`/`443`, gRPC) will consistently return `Timeout reading banner` on passive TCP connects. Always pivot to container/service attribution before escalating.
- **Wildcard Binding Exposure Risk (`0.0.0.0` / `[::]`)**: Even when an alert triggers on `127.0.0.1`, Docker's default `-p 5432:5432` publishes on all host interfaces (`0.0.0.0:5432` and `[::]:5432`). Always report this exposure and recommend binding explicitly to `127.0.0.1:<port>:<port>` unless LAN access is required.
- **Empty User DB Registry Is Not an Anomaly**: An empty `getDatabaseConnectionsList` response (`[]`) is expected for internal platform infrastructure containers like `nadia-postgres`; verify authorization against the container image, name, and uptime rather than relying on the user DB registry alone.
- **Unmatched Port Escalation Guardrail**: If `dockerListContainers` returns no running container publishing the flagged port—or if Docker is unreachable—do **not** mark the anomaly as a false positive. Flag it as **Unverified / Requires Host-Level Inspection** (native OS process/socket ownership check).
- **Read-Only Triage Discipline**: Never stop containers, rebind ports, or prune stale exited containers automatically during anomaly triage; surface cleanup and hardening actions as explicit recommendations awaiting user approval.
