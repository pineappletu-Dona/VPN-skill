---
name: crosscloud-proxy-ops
description: >-
  End-to-end knowledge base and operational runbook for CrossCloud / Codex-VPN proxy systems:
  China Mobile (CMCC) optimization, Hong Kong + US AI split-routing VPS selection & procurement,
  Windows/macOS/iOS (Clash Verge, Stash, ClashX, Shadowrocket) anti-deadlock DNS and Apple compatibility,
  commercial-grade opaque privacy subscription shields (`/?<token>`), zero-downtime BBR + sing-box
  (VLESS Reality / AnyTLS / Hysteria2) deployment, and real-ISP troubleshooting.
  Use whenever designing, purchasing, deploying, auditing, hardening, or troubleshooting CrossCloud
  or self-hosted Clash/Mihomo/Shadowrocket proxy infrastructure. Never embed secrets or credentials.
---

# CrossCloud Proxy Ops Knowledge Base

Canonical architecture, procurement strategy, privacy hardening, and multi-platform operations guide for `Codex-VPN`. Treat server-generated configs and the SQLite node registry as the single source of truth; clients only ingest and verify.

## Security & Secret Hygiene (Mandatory)

- **Never** write, print, commit, or embed VPS passwords, SSH credentials, UUIDs, Reality keys, AnyTLS/Hysteria2/SS passwords, live opaque subscription tokens, personal emails, or residential IPs in docs, logs, or skills.
- Keep all credentials strictly inside server-side `/etc/codex-vpn/` (`chmod 600`), `/var/lib/codex-vpn/control.sqlite3`, or Marzban's database.

## Core Architecture Invariants

1. **Protocol Stack (`sing-box` + BBR/fq)**:
   - Always enable `tcp_congestion_control=bbr`, `default_qdisc=fq`, and `tcp_mtu_probing=1`.
   - Deploy modern censorship- and QoS-resistant protocols: **VLESS + XTLS-Vision + Reality (TCP 443)**, **AnyTLS (TCP 9443)**, and **Hysteria2 with adaptive BBR (UDP 443, never aggressive Brutal on China Mobile)**.
   - For US/high-loss VPS behind China Mobile (`CMCC`), supplement with verified **Cloudflare Anycast clean edges** (`172.66.0.1`, `172.66.43.1`, `172.66.40.1`) over WebSocket + TLS.
2. **Routing & Anti-Deadlock DNS**:
   - Keep `mode: rule` with mainland China `DIRECT` (`GEOSITE,cn` + `GEOIP,cn` on Mihomo; `GEOIP,CN` + domestic rules on Apple/Stash) and final `MATCH` fallback to the proxy group.
   - Use **pure-IP domestic DNS** (`223.5.5.5`, `119.29.29.29`, `114.114.114.114`) with `enhanced-mode: fake-ip`, `fallback: []`, and `geoip: false` to prevent Clash DNS deadlocks on mobile/ISP networks.
3. **Privacy-Hardened Opaque Subscriptions**:
   - Serve a single universal URL `https://<custom-domain-or-tunnel>/?<512-bit-opaque-token>` with zero sensitive path keywords (`/sub/`, `clash`, `vpn`, `yaml`).
   - Auto-adapt response format by proxy `User-Agent` (Mihomo / Apple / Legacy ClashX / Shadowrocket Base64), return **empty `200 OK` (0 bytes, zero metadata)** to web browsers/crawlers/scanners, hide Nginx versions (`server_tokens off`), emit neutral `filename=Profile.yaml`, and disable legacy `/sub/*` paths once clients migrate.
4. **Low-Latency 30–50ms Hong Kong + US AI Split-Routing**:
   - Use a **CMI/CMIN2-optimized Hong Kong VPS** (e.g., DMIT `HKG.EB`, Alibaba Cloud Int'l HK ECS + CDT, ISIF `HKG-CO`, YxVM HK optimized) as the 30ms entry for daily browsing/YouTube/GitHub.
   - Chain only AI/region-locked traffic (OpenAI/ChatGPT, Claude, Gemini) from the HK entry to a US landing VPS via `dialer-proxy` / `sing-box` outbound routing so daily speed stays 30–50ms while AI gets clean US IP egress.

## Progressive-Disclosure Reference Modules

Read the relevant reference file on demand instead of guessing:

- **Client Compatibility, DNS & Verification Checklist**: [references/platform-checklist.md](references/platform-checklist.md)
  - Windows/macOS Clash Verge Rev, Apple Stash / ClashX Meta / Legacy ClashX (fixing "地址无效"), iPhone Shadowrocket, and `Subscription-Userinfo` live traffic bar.
- **China Mobile Routing, HK VPS Selection & Ordering Strategy**: [references/china-mobile-and-vps-selection.md](references/china-mobile-and-vps-selection.md)
  - Live-tested CMCC latency/loss data, recommended providers & ordering rules (ISIF, YxVM, Alibaba Cloud Int'l HK + CDT 200GB free, DMIT `HKG.EB`), eliminated pitfalls (`HKG.T1`, non-CMI budget HK), HK + US AI split-routing, and overseas no-filing domains.
- **Privacy Subscription Shield & Anti-Probing Design**: [references/privacy-subscription-shield.md](references/privacy-subscription-shield.md)
  - Opaque URL format, HMAC-derived per-platform pinned tokens, User-Agent detection matrix, stealth browser/crawler blocking, brute-force rate limiting, Nginx hardening, token rotation, and `/sub/*` kill-switch migration SOP.
- **Zero-Downtime Deployment & Real-ISP Diagnostics SOP**: [references/deployment-and-troubleshooting.md](references/deployment-and-troubleshooting.md)
  - Running `deploy/retrofit-modern-stack.sh` with `--domain`, Marzban coexistence, avoiding macOS `utun` false positives during ISP tests (`--interface en0` + AliDNS `--resolve`), and post-change verification.

## Standard Operational Workflow

1. **Before any server/subscription change**: Check existing services and keep a rollback backup (`deploy/install.sh` auto-backs up to `/root/codex-vpn-backup-*`).
2. **Validate generated YAML**: Run `python3 scripts/validate_subscription.py <file.yaml>` and confirm all routing checks pass (never print credentials).
3. **Reload safely**: Always run `nginx -t` before `systemctl reload nginx`, and `sing-box check -c /etc/codex-vpn/sing-box.json` before restarting `crosscloud-singbox.service`.
4. **Verify live across all personas**:
   - Browser / `curl` UA on opaque URL → `HTTP 200`, `0 bytes`, no `Subscription-Userinfo`, `X-Robots-Tag: noindex`.
   - Wrong/missing token → `HTTP 404`, `0 bytes`.
   - `clash-verge` / `Shadowrocket` / `Stash` UAs → `HTTP 200`, correct format, neutral `Profile.yaml`, live `Subscription-Userinfo`.
   - Test over real ISP interface (`en0`, bypassing local TUN) before claiming mobile reachability.
