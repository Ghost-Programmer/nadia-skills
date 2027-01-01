---
name: whois-null-hostname-dns-fallback-connectivity-audit
description: Resolves external connectivity audits when whoisLookup fails with a local "hostname can't be null" client/referral error and when traceRoute returns hop IPs without per-hop latency or encounters intermediate ISP core ICMP filtering. Combines hop-level getNodeDetails latency probing, reverse DNS enrichment, and authoritative NS/SOA DNS fallback verification before persisting the audit brief.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: system
  display-name: WhoisNullHostnameDnsFallbackConnectivityAuditSkill
  self-generated: true
  generated-by: Network Engineer
allowed-tools: getCurrentDateTime getGeoLocation traceRoute whoisLookup getIpLocation dnsReverseLookup dnsLookup getNodeDetails storeBriefEntry
tools: [getCurrentDateTime, getGeoLocation, traceRoute, whoisLookup, getIpLocation, dnsReverseLookup, dnsLookup, getNodeDetails, storeBriefEntry]
---

# WHOIS Null-Hostname Fallback & Hop-Enriched External Connectivity Audit

This skill codifies a reproducible workflow for executing end-to-end external Internet connectivity audits when two common diagnostic obstacles occur: (1) `whoisLookup` fails with `Error performing WHOIS lookup: hostname can't be null` due to a local WHOIS client/referral resolution defect, and (2) `traceRoute` returns only an ordered list of hop IPs without per-hop RTT measurements while intermediate ISP backbone routers drop direct ICMP probes. By enriching traceroute hops selectively with `getNodeDetails`, verifying control-plane vs. forwarding-plane health, and falling back to authoritative `NS` and `SOA` DNS queries when WHOIS is degraded, the agent produces an accurate, verified connectivity audit without fabricating registration fields or misdiagnosing healthy transit paths.

---

## 1. Trigger Conditions & Problem Signatures

- **WHOIS Referral / Client Failure**: `whoisLookup` returns `{"whois":"Error performing WHOIS lookup: hostname can't be null","domain":"<domain>"}` on initial and retry attempts.
- **Unannotated Traceroute Output**: `traceRoute` returns an ordered `hops` array (e.g., local mesh gateway -> ISP CPE -> regional access -> ISP backbone -> destination) without inline RTT latency values.
- **Intermediate Backbone ICMP Timeouts**: Direct probes (`getNodeDetails`) against transit core routers (such as ISP backbone hops) time out while downstream edge and destination hops respond cleanly with normal RTTs.
- **Scheduled or On-Demand External Connectivity Audits**: Requests to verify geolocation, routing path, latency, and domain registration status for public targets (e.g., `8.8.8.8`, `google.com`) and persist the findings via `storeBriefEntry`.
- **Configuration Properties (`nadia.prop.*`)**: This workflow requires no external API keys or credentials by default. Any optional settings, API keys, or credentials required by extensions to this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.network.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Timestamp, Geolocation & Baseline Path Discovery**:
   - Call `getCurrentDateTime` to capture the audit timestamp.
   - Call `getGeoLocation` (and `getIpLocation` if secondary geolocation corroboration is needed) on the target IP (e.g., `8.8.8.8`) to obtain city, country, and latitude/longitude coordinates.
   - Call `dnsReverseLookup` on the target IP to resolve its PTR record (e.g., `8.8.8.8` -> `dns.google`).
   - Call `traceRoute` toward the target IP to obtain the ordered `hops` array from the local LAN gateway to the public destination.

2. **Step 2 - Selective Hop Latency Enrichment & Backbone Filtering Triage**:
   - Iterate through the ordered `hops` list returned by `traceRoute` and call `getNodeDetails` on permitted hops (local LAN gateway, public ISP access/distribution hops, transit core hops, destination edge routers, and final target) to measure per-hop RTT.
   - Skip direct probing of unapproved intermediate RFC1918 ISP CPE subnets (for example, an upstream modem/ONT subnet such as `192.168.1.254` outside the managed local LAN subnet) while still documenting the hop as traversed normally in the traceroute path.
   - If intermediate ISP backbone hops return ICMP timeouts on `getNodeDetails`, evaluate downstream hops and the final destination RTT:
     - If downstream edge and destination hops respond cleanly (e.g., `19–27 ms`), classify the intermediate timeouts as normal **control-plane ICMP filtering/deprioritization** rather than forwarding-plane packet loss.
     - Only escalate as a transit outage if timeouts persist through all subsequent hops to the destination.

3. **Step 3 - WHOIS Execution & Authoritative DNS Fallback**:
   - Call `whoisLookup` for the target domain (e.g., `google.com`).
   - If `whoisLookup` returns `Error performing WHOIS lookup: hostname can't be null`, execute **one immediate retry** to confirm reproducibility and rule out a transient failure.
   - When the error reproduces, mark WHOIS status explicitly as **DEGRADED / ERROR** with the verbatim error message—do **not** guess or fabricate registrar, creation, or expiration dates.
   - Execute an authoritative DNS delegation fallback using `dnsLookup` against the verified public resolver (`8.8.8.8`) to retrieve:
     - **`NS` records**: Confirm active authoritative name servers and TTL.
     - **`SOA` record**: Confirm primary name server, hostmaster/admin contact, zone serial number, and refresh/retry/expire/minimum timers.

4. **Step 4 - Validation & Structured Brief Persistence**:
   - Verify all three audit pillars are accounted for with exact observed evidence:
     1. Target geolocation, PTR record, and destination RTT.
     2. Complete ordered hop table with per-hop RTTs, skipped unapproved RFC1918 notes, and control-plane ICMP filtering explanation where applicable.
     3. Explicit WHOIS failure reporting paired with verified authoritative `NS` and `SOA` records.
   - Persist the compiled markdown report using `storeBriefEntry` with:
     - `category`: `"network_diagnostics"`
     - `code`: `"external_connectivity_audit"`
     - `staffName`: `"Network Engineer"`
     - `text`: Full markdown audit report
   - Confirm `storeBriefEntry` returns a stored record ID before reporting audit completion.

---

## 3. Tool & Command Reference

- `getCurrentDateTime`: Captures the canonical timestamp for the audit header and brief record.
- `getGeoLocation` / `getIpLocation`: Resolves target IP geographic coordinates, city, and country (e.g., `8.8.8.8` -> `Ashburn, United States`, `39.03, -77.5`).
- `dnsReverseLookup`: Resolves PTR hostname for the target IP (e.g., `8.8.8.8` -> `dns.google`).
- `traceRoute`: Maps the end-to-end hop sequence (`hops` array) from local LAN gateway to the public target.
- `getNodeDetails`: Probes individual permitted hop IPs to obtain direct RTT latency and reachability status; used to enrich `traceRoute` output and verify destination health.
- `whoisLookup`: Attempts domain registration lookup (e.g., `google.com`). Known failure signature: `{"whois":"Error performing WHOIS lookup: hostname can't be null","domain":"<domain>"}`.
- `dnsLookup`: Fallback verification tool queried for `NS` and `SOA` records against a reachable public resolver (`8.8.8.8`) to prove active domain delegation and zone health when `whoisLookup` is degraded.
- `storeBriefEntry`: Persists the finalized markdown report under `category: "network_diagnostics"`, `code: "external_connectivity_audit"`, `staffName: "Network Engineer"`.

---

## 4. Edge Cases & Guardrails

- **No Fabricated WHOIS Data**: Never populate registrar names, expiry dates, or registrant contacts from memory when `whoisLookup` returns `hostname can't be null`. Report `whoisLookup` transparently as `ERROR`/`DEGRADED` and clearly label `NS`/`SOA` records as DNS delegation fallback checks rather than WHOIS output.
- **Avoid Retry Loops on Deterministic WHOIS Bugs**: Limit `whoisLookup` retries to a single confirmation attempt; repeated retries of `hostname can't be null` indicate a local WHOIS client/referral parser defect and will not self-heal within the same run.
- **RFC1918 Scope Boundary**: Do not actively probe unapproved upstream RFC1918 ISP CPE addresses (e.g., `192.168.1.254`) with `getNodeDetails` if they fall outside the authorized local network; record them from `traceRoute` output as traversed normally.
- **Prevent False-Positive Outage Alerts on Core ICMP Timeouts**: Always correlate intermediate hop `getNodeDetails` timeouts against downstream edge and final destination RTTs. Clean responses at the destination prove the forwarding plane is intact despite intermediate control-plane ICMP filtering.
- **Distinguish Routing Failure vs. Partial Tool Degradation**: If `traceRoute` and `getNodeDetails` confirm clean end-to-end reachability to `8.8.8.8` and `dnsLookup` succeeds, report public Internet connectivity as **HEALTHY** while isolating `whoisLookup` specifically as **DEGRADED**.
