---
name: wan-gateway-timeout-hop-isolation
description: Diagnoses WAN gateway offline and internet connectivity timeout alerts by systematically isolating local OS/NIC health, Hop-1 Wi-Fi or mesh backhaul latency and packet loss, dual-stack routing paths, Double NAT hops, and DNS resolution delays. Trigger when a host reports WAN Gateway unreachable, connect timed out, or intermittent internet drops to distinguish local LAN/mesh degradation from true ISP or DNS outages.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: system
  display-name: WanGatewayTimeoutHopIsolationSkill
  self-generated: true
  generated-by: Network Engineer
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# WAN Gateway Timeout & Hop-1 Latency Isolation

Resolves false-positive or intermittent `WAN Gateway` offline and `Connect timed out` alerts by methodically separating local host scheduling/NIC faults, Hop-1 Wi-Fi/mesh backhaul congestion, upstream ISP outages, Double NAT hops, and DNS resolution failures. This multi-layer workflow produces an evidence-backed fault-domain table rather than assuming an upstream WAN outage from a single timed-out probe.

---

## 1. Trigger Conditions & Problem Signatures

- Monitoring alerts such as `NETWORK CRITICAL HOST OFFLINE`, `Host WAN Gateway is not responding to network probes`, or `Internet connectivity drop: Connect timed out`.
- User reports of intermittent internet drops, slow page loads, or high jitter where OS network status still reports `Internet` connectivity.
- Requests to diagnose routing path, DNS resolution, and gateway status following a connectivity timeout.
- **Configuration Properties (`nadia.prop.*`)**: No custom properties are required by default. Any optional overrides (such as custom probe targets or alert thresholds) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.network.probeTargets`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification (Local OS, CPU & NIC Health)**
   - Rule out local CPU starvation, NIC hardware errors, or link drops before blaming the LAN or ISP.
   - Check OS connectivity profile (`Get-NetConnectionProfile`), CPU utilization, active adapter link speed/errors/discards (`Get-NetAdapter`, `Get-NetAdapterStatistics`), and live RX/TX throughput.
   - On wireless hosts, inspect Wi-Fi PHY metrics (`netsh wlan show interfaces`) to capture SSID, band/channel, radio type, signal percentage/RSSI, TX/RX rates, and the associated **AP BSSID**.
   - Run a loopback ping (`ping -n 4 127.0.0.1`); healthy local scheduling returns `<1 ms` with `0%` loss.

2. **Step 2 - Hop-by-Hop Latency & Mesh Backhaul Isolation**
   - Discover the active IPv4 default gateway, IPv6 link-local gateway (with interface index `%<ifIndex>`), and at least one neighboring local LAN host (`Get-NetNeighbor`).
   - Compare the associated Wi-Fi **AP BSSID** against the IPv4 default gateway's ARP MAC address (`Get-NetNeighbor -IPAddress <ipv4-gateway>`). A mismatch on a mesh network indicates the client is traversing a **mesh satellite node** rather than the primary router.
   - Execute multi-packet ICMP probes (`ping -n 10` for gateways, `ping -n 4` for peers) against:
     1. Loopback (`127.0.0.1`)
     2. Local IPv4 gateway (e.g., `192.168.x.1`)
     3. Local IPv6 link-local gateway (`fe80::...%<ifIndex>`)
     4. Another local LAN peer on the same subnet
     5. Upstream ISP modem/gateway (if a second RFC1918 hop appears in traceroute)
     6. Public IPv4 and IPv6 targets (`1.1.1.1`, `8.8.8.8`, `2606:4700:4700::1111`)
   - **Isolation Rule**: If loopback is `<1 ms` (`0%` loss) while the IPv4 gateway, IPv6 gateway, and a local LAN peer all exhibit elevated latency (`>30–50 ms` average or multi-hundred-millisecond spikes) or packet loss, the fault is isolated to **Hop 1 (local Wi-Fi link or mesh backhaul)**—not the ISP.

3. **Step 3 - Dual-Stack Routing Path & Outbound TCP Verification**
   - Inspect IPv4 (`0.0.0.0/0`) and IPv6 (`::/0`) routing tables (`Get-NetRoute`) to verify unambiguous default routes and confirm virtual adapters (Hyper-V, WSL, VPN) do not inject conflicting default gateways or lower-metric routes.
   - Run dual-stack traceroutes (`tracert -d -4 -w 1500 1.1.1.1` and `tracert -d -6 -w 1500 2606:4700:4700::1111`) to:
     - Pinpoint which hop first introduces high latency spikes or `*` timeouts.
     - Identify **Double NAT** (e.g., Hop 1 private router `192.168.x.1` followed by Hop 2 ISP gateway `192.168.1.254` or `10.x.x.x`).
   - Verify outbound application-layer reachability over TCP/443 (`Test-NetConnection -ComputerName 1.1.1.1 -Port 443` and an IPv6-capable endpoint such as `google.com`) to distinguish a fully offline WAN from intermittent probe timeouts caused by Hop-1 packet loss.

4. **Step 4 - DNS Resolution & Uncached Latency Profiling**
   - List configured DNS servers per active interface (`Get-DnsClientServerAddress`).
   - Test DNS resolution using `Resolve-DnsName` wrapped in `Measure-Command` across:
     - System default resolver (`A` and `AAAA` records)
     - Router IPv4 DNS server directly (`-Server <ipv4-dns>`)
     - Router IPv6 DNS server directly (`-Server <ipv6-dns>`)
     - Direct public resolver (`-Server 1.1.1.1`) using distinct uncached domains (e.g., `example.com`, `github.com`, `wikipedia.org`)
   - **Interpretation**: If queries succeed across resolvers but show intermittent `>1,000 ms` spikes, DNS is operational and the delay reflects UDP retries triggered by Hop-1 packet loss rather than a broken resolver.

5. **Step 5 - Validation & Actionable Remediation**
   - Compile a structured summary comparing Gateway/Link Status (Min/Avg/Max ms and loss %), Routing Path (IPv4/IPv6 hops + Double NAT status), and DNS Resolution status.
   - Confirm whether WAN is up (`IPv4Connectivity`/`IPv6Connectivity: Internet` and TCP/443 succeeding) despite probe timeouts.
   - Recommend targeted next steps matched to the isolated fault domain:
     - **Mesh Hop Degradation (BSSID != Gateway MAC)**: Check mesh backhaul health in the router management app and reboot the mesh satellite node and primary router.
     - **NIC vs. LAN A/B Isolation**: Run a continuous gateway ping (`ping -t <ipv4-gateway>`) from a second LAN device or wired Ethernet port to separate local Wi-Fi adapter issues from shared airtime/mesh saturation.
     - **Optional Hardening (Double NAT)**: Recommend IP Passthrough / Bridge Mode on the upstream ISP gateway only as secondary hardening—explicitly noting it is not the root cause of Hop-1 latency.

---

## 3. Tool & Command Reference

All diagnostics run via `executeSessionCommand` using read-only PowerShell and Windows networking utilities:

- **OS Connectivity, CPU & NIC Health**:
  ```powershell
  Get-NetConnectionProfile | Format-Table Name, InterfaceAlias, IPv4Connectivity, IPv6Connectivity
  (Get-CimInstance Win32_Processor).LoadPercentage
  Get-NetAdapter | Where-Object Status -eq 'Up' | Format-Table Name, InterfaceDescription, LinkSpeed, MacAddress
  Get-NetAdapterStatistics | Format-Table Name, ReceivedBytes, SentBytes, ReceivedDiscardedPackets, ReceivedPacketErrors, OutboundDiscardedPackets, OutboundPacketErrors
  netsh wlan show interfaces
  ```
- **Routing Tables, Gateways & ARP/Neighbor Discovery**:
  ```powershell
  Get-NetRoute -DestinationPrefix '0.0.0.0/0','::/0' | Format-Table AddressFamily, InterfaceAlias, InterfaceIndex, NextHop, RouteMetric
  Get-NetNeighbor -AddressFamily IPv4 -State Reachable,Stale | Select-Object -First 10 IPAddress, LinkLayerAddress, State, InterfaceAlias
  ```
- **Hop-by-Hop Latency & Loss Probes**:
  ```powershell
  ping -n 4 127.0.0.1
  ping -n 10 <ipv4-gateway>
  ping -n 4 <ipv6-link-local-gateway>%<ifIndex>
  ping -n 4 <lan-peer-ip>
  ping -n 10 <upstream-isp-gateway-if-double-nat>
  ping -n 4 1.1.1.1
  ping -n 4 8.8.8.8
  ping -n 4 2606:4700:4700::1111
  ```
- **Dual-Stack Path & TCP/443 Reachability**:
  ```powershell
  tracert -d -4 -w 1500 1.1.1.1
  tracert -d -6 -w 1500 2606:4700:4700::1111
  Test-NetConnection -ComputerName 1.1.1.1 -Port 443
  Test-NetConnection -ComputerName google.com -Port 443
  ```
- **DNS Configuration & Timed Uncached Queries**:
  ```powershell
  Get-DnsClientServerAddress | Where-Object ServerAddresses | Format-Table InterfaceAlias, AddressFamily, ServerAddresses
  (Measure-Command { Resolve-DnsName -Name example.com -Server <ipv4-dns> -DnsOnly }).TotalMilliseconds
  (Measure-Command { Resolve-DnsName -Name github.com -Server <ipv4-dns> -DnsOnly }).TotalMilliseconds
  (Measure-Command { Resolve-DnsName -Name wikipedia.org -Server 1.1.1.1 -DnsOnly }).TotalMilliseconds
  ```

---

## 4. Edge Cases & Guardrails

- **Do not misinterpret ICMP TTL-exceeded suppression**: ISP residential gateways and core routers frequently drop or deprioritize ICMPv6/ICMPv4 TTL-exceeded packets, showing `* * *` at an intermediate hop (e.g., Hop 2 on IPv6) while downstream hops and TCP/443 succeed. Always evaluate end-to-end reachability and where latency first spikes.
- **Strong Wi-Fi RSSI does not guarantee a healthy path**: High client-to-AP signal (e.g., `95%` / `-38 dBm`) only measures the link to the nearest mesh node. Always compare AP BSSID against the gateway MAC to catch degraded wireless mesh backhaul behind a strong local AP signal.
- **Separate Double NAT from Hop-1 degradation**: Detecting two RFC1918 hops (e.g., `192.168.86.1` → `192.168.1.254`) is useful context, but if severe latency/loss already appears at Hop 1 (`192.168.86.1`) and LAN peers, do not misattribute the outage alert to Double NAT.
- **Check virtual adapters without jumping to conclusions**: Hyper-V, Docker, and WSL vSwitches create private subnets (`172.x.x.x`), which are benign unless they publish a competing `0.0.0.0/0` or `::/0` default route.
- **Keep diagnostics non-disruptive**: Never automatically disable/restart the active network adapter or flush routes/DHCP leases during initial diagnosis—doing so can sever remote agent sessions. Present adapter cycling and router/mesh reboots as explicit user recommendations.
