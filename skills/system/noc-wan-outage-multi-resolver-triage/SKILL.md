---
name: noc-wan-outage-multi-resolver-triage
description: Triages NOC WAN/DNS outage alerts (`wan_outage_detected`) where the local gateway remains healthy by verifying LAN/DNS reachability, comparing multi-provider anycast RTTs (`1.1.1.1`/`1.0.0.1` vs. `8.8.8.8`/`9.9.9.9`), checking Spring microservice impact, logging an executive brief, and structuring escalation to `@Network Operations Engineer` for upstream BGP/radar correlation.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: system
  display-name: NocWanOutageMultiResolverTriageSkill
  self-generated: true
  generated-by: Production Support Engineer
allowed-tools: getCurrentDateTime listSpringDiscoveryServers getNodeDetails dnsResolve getBriefEntries dnsLookup searchMemory executeSessionCommand scanPorts storeBriefEntry
tools: [getCurrentDateTime, listSpringDiscoveryServers, getNodeDetails, dnsResolve, getBriefEntries, dnsLookup, searchMemory, executeSessionCommand, scanPorts, storeBriefEntry]
---

# NOC WAN Outage Multi-Resolver Differential Triage

Provides a repeatable Production Support Engineer incident-triage workflow for `noc` `wan_outage_detected` alerts—especially when the local gateway and DNS remain responsive while an external WAN probe (such as `1.1.1.1`) reports `Unreachable` or recovers transiently with asymmetric latency. This workflow isolates local router faults from transient WAN flaps or provider-specific anycast/peering anomalies, checks downstream Spring fleet impact, records a structured executive brief, and hands off precise correlation inputs to `@Network Operations Engineer` without prematurely plotting unconfirmed regional outage pins.

---

## 1. Trigger Conditions & Problem Signatures

- **NOC Alert Signature**: Incoming alert from source `noc` with event `wan_outage_detected` and probe output showing a healthy local gateway/DNS alongside an unreachable external probe (e.g., `Gateway=6 ms, WAN(1.1.1.1)=Unreachable, DNS=1 ms (GW <gateway-ip>)`).
- **Transient Recovery / Anycast Asymmetry**: Subsequent live verification shows the alerted probe (`1.1.1.1`) has recovered, but exhibits noticeably elevated RTT compared to independent public DNS comparators (e.g., Cloudflare `1.1.1.1`/`1.0.0.1` at `47–54 ms` vs. Google `8.8.8.8` at `22 ms`).
- **Cross-Team Escalation Requirement**: Alert requires coordination with `@Network Operations Engineer` (`InternetOutageInvestigatorSkill`), conditional World Map plotting only upon confirmed regional/ISP outage, and executive brief logging.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab. This local triage workflow requires no external API keys (`properties: []`).

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Timestamp, Site Context & Prior Incident Check**:
   - Call `getCurrentDateTime` to anchor the exact local and UTC incident window for downstream radar/BGP correlation.
   - Call `searchMemory` and `getBriefEntries` to retrieve site geographic context (city/region/coordinates, ISP context if recorded) and check for recent related `network_diagnostics` briefs to avoid duplicate tickets.

2. **Step 2 - Local Gateway & LAN DNS Verification**:
   - Probe the local gateway IP reported in the alert (e.g., `192.168.86.1`) using `getNodeDetails` to verify ICMP latency remains stable relative to the alert baseline.
   - Run `scanPorts` on the local gateway for TCP port `53` to confirm the local DNS forwarder is accepting connections.
   - Run `dnsResolve` on an external hostname (e.g., `cloudflare.com`) to verify end-to-end A/AAAA resolution through the local resolver.

3. **Step 3 - Multi-Provider External WAN Differential Probing**:
   - Probe the alerted WAN target and multiple independent public anycast comparators using `getNodeDetails`:
     - Primary alerted endpoint: `1.1.1.1` (`one.one.one.one`)
     - Same-provider secondary: `1.0.0.1` (`one.one.one.one`)
     - Independent comparators: `8.8.8.8` (`dns.google`) and `9.9.9.9` (`dns9.quad9.net`)
   - Verify application-layer reachability and direct resolution on the alerted target using `scanPorts` (TCP `443` on `1.1.1.1`) and `dnsLookup` (e.g., `A` record lookup on `1.1.1.1` / `one.one.one.one`), supplementing with `executeSessionCommand` if additional repeated ping/DNS diagnostics are needed.
   - Classify the live state using comparative RTTs:
     - **All external targets unreachable, gateway healthy**: Active WAN/ISP or modem upstream outage.
     - **Gateway unreachable or TCP/53 closed**: Local router/LAN fault.
     - **All targets reachable, single provider elevated (e.g., `1.1.1.1`/`1.0.0.1` ~2×+ higher RTT than `8.8.8.8`)**: Transient recovery with likely provider-specific anycast/BGP reroute or peering congestion; keep status **GREEN (Recovered / Monitoring)** and flag for upstream correlation.

4. **Step 4 - Downstream Spring Microservice Fleet Impact Check**:
   - Call `listSpringDiscoveryServers` to determine whether any Spring Boot discovery registries or Actuator-monitored services suffered cascading failures.
   - Explicitly record `NONE CONFIGURED` if `listSpringDiscoveryServers` returns `[]` so leadership knows automated Actuator correlation is not active rather than assuming silent fleet coverage.

5. **Step 5 - Executive Brief Logging & Structured Handoff**:
   - Call `storeBriefEntry` to log the triage summary under `category: "network_diagnostics"` with a deterministic code `wan_outage_<YYYYMMDD_HHMM>`, capturing the status, per-target probe table, RTT differential, and Spring fleet status. Capture the returned Brief ID.
   - Escalate to `@Network Operations Engineer` with a concise, actionable handoff containing:
     - Exact local and UTC correlation window (e.g., ±10 minutes around the alert).
     - Site region/coordinates from memory context and relevant target ASN (e.g., `AS13335` for Cloudflare) plus local ISP ASN.
     - Request to run `InternetOutageInvestigatorSkill` (`cloudflareRadarGetOutages`, `cloudflareRadarGetTrafficAnomalies`, `cloudflareRadarGetBgpEvents`, `gdeltSearchArticles`).
     - Instruction to plot on the World Map (`addMapPin` with `category: "outage"`, color `"#f59e0b"`, and `setFlag`) **only if** an ISP or regional outage is confirmed.
     - The exact executive brief ID and code (`wan_outage_<YYYYMMDD_HHMM>`) for appending the final verdict.

6. **Step 6 - Validation**:
   - Confirm local gateway ICMP latency, TCP/53 status, external DNS resolution, and multi-resolver RTT measurements are all populated with concrete tool evidence.
   - Confirm the executive brief was persisted (`storeBriefEntry` returned a brief ID) and that no uncorroborated regional outage pin was created prior to radar/BGP verification.

---

## 3. Tool & Command Reference

- `getCurrentDateTime`: Establishes exact incident timestamp for brief coding (`wan_outage_<YYYYMMDD_HHMM>`) and UTC conversion for Cloudflare Radar / GDELT queries.
- `searchMemory` / `getBriefEntries`: Retrieves site location/ISP context and recent `network_diagnostics` entries to check for recurring flaps.
- `getNodeDetails`: Queries ICMP ping RTT and reverse hostname for the local gateway (`<gateway-ip>`) and comparative external endpoints (`1.1.1.1`, `1.0.0.1`, `8.8.8.8`, `9.9.9.9`).
- `scanPorts`: Confirms service-level port reachability—specifically TCP `53` on the local gateway and TCP `443` on `1.1.1.1`.
- `dnsResolve` / `dnsLookup`: Validates active A/AAAA domain resolution (e.g., `cloudflare.com`) and direct DNS query responses with TTLs.
- `executeSessionCommand`: Runs supplementary local network diagnostics (e.g., repeated RTT sampling or traceroute/DNS checks) when single-probe results are inconclusive.
- `listSpringDiscoveryServers`: Checks registered Spring discovery servers for microservice blast-radius assessment.
- `storeBriefEntry`: Persists the structured incident triage record (`category: "network_diagnostics"`, `code: "wan_outage_<YYYYMMDD_HHMM>"`) and returns the Brief ID referenced in the escalation.

---

## 4. Edge Cases & Guardrails

- **Do Not Prematurely Plot World Map Outage Pins**: A single local `wan_outage_detected` probe—especially one that recovers within minutes—is insufficient proof of a regional or ISP outage. Defer `addMapPin` / `setFlag` until `@Network Operations Engineer` confirms an external event via Cloudflare Radar / BGP / GDELT.
- **Avoid Single-Endpoint Bias**: Never judge full WAN health from `1.1.1.1` alone. Always test at least one independent provider (`8.8.8.8` and/or `9.9.9.9`) alongside the secondary address of the alerted provider (`1.0.0.1`) to separate Cloudflare-specific anycast rerouting from a local ISP link drop.
- **Handle Empty Service Discovery Explicitly**: When `listSpringDiscoveryServers` returns `[]`, report `NONE CONFIGURED` rather than `0 outages / healthy`, avoiding false assurance about unmonitored microservices.
- **Distinguish Local vs. UTC Timestamps**: Always include both local time and UTC in the escalation handoff; Cloudflare Radar and BGP event feeds are indexed in UTC and off-by-timezone queries cause missed correlations.
- **Fallback When All External Resolvers Fail**: If `1.1.1.1`, `8.8.8.8`, and `9.9.9.9` are all unreachable while the local gateway responds, escalate immediately as an active **RED** WAN/ISP outage and pivot to hop-by-hop isolation (`wan-gateway-timeout-hop-isolation`) if gateway latency also degrades.
