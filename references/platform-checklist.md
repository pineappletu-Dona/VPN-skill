# Multi-Platform Client Compatibility & Anti-Deadlock Checklist

## 1. Root Causes of Historical Cross-Platform Failures

| Symptom | Root Cause | Permanent Fix in `Codex-VPN` |
| :--- | :--- | :--- |
| **Apple Clash / Stash reports 「地址无效 / Invalid URL」** | (a) Mihomo-only fields (`type: anytls`, `geodata-mode: true`, `GEOSITE,cn`) rejected by Stash/older Apple Clash parsers; (b) `Content-Disposition` filename wrapped in escaped quotes (`\"...\"`) or missing clean UTF-8/ASCII token; (c) `*.workers.dev` blocked/SNI-reset directly on China Mobile. | Separate `apple` profile (strips `anytls`, `geodata-mode`, `GEOSITE`; keeps Reality + Hy2 + VLESS WS + SS + `GEOIP,CN`), unquoted `Content-Disposition: attachment; filename=Profile.yaml`, HTTPS over Cloudflare Tunnel or custom domain. |
| **Subscription imports, nodes show delay, but all foreign sites fail to open** | Clash DNS deadlock: `nameserver` used DoH (`https://dns.alidns.com/dns-query`) or `fallback` used `https://1.1.1.1/dns-query` with `geoip: true`, causing bootstrap loop when GeoIP DB was missing or proxy wasn't up yet. | Use pure-IP domestic DNS (`223.5.5.5`, `119.29.29.29`, `114.114.114.114`) in both `default-nameserver` and `nameserver`, set `enhanced-mode: fake-ip`, `fallback: []`, and `fallback-filter.geoip: false`. |
| **iPhone 5G (China Mobile) times out while PC Wi-Fi works** | (a) South/Central China Mobile international egress drops 85–95% of direct US East TCP/UDP; (b) Hysteria2 configured with aggressive fixed Brutal (`300 Mbps`) triggers CMCC UDP policing; (c) Cloudflare IP `104.16.230.132` degraded on CMCC. | Place verified CMCC-clean Cloudflare Anycast edges (`172.66.0.1`, `172.66.43.1`, `172.66.40.1`) at top priority for US VPS; switch Hysteria2 to adaptive BBR (remove `up_mbps`/`down_mbps`); or upgrade entry VPS to Hong Kong CMI/CMIN2. |
| **Windows / macOS Clash Verge shows no traffic usage bar** | Static Nginx file serving omitted `Subscription-Userinfo` header. | Proxy all subscriptions through `diagnostics_server.py`, dynamically emitting `Subscription-Userinfo: upload=...; download=...; total=...; expire=...` backed by Linux `/proc/net/dev` cycle counter + Marzban usage + `provider_capacity`. |

## 2. Recommended Clients by Platform

All clients below use the **exact same single opaque privacy URL** (`https://<host>/?<token>`); the server detects `User-Agent` automatically:

| Platform | Recommended Client | Auto-Served Format | Notes |
| :--- | :--- | :--- | :--- |
| **Windows** | **Clash Verge Rev** (Mihomo core) | Mihomo YAML (`Profile.yaml`) | Full support for VLESS Reality, AnyTLS, Hysteria2, VLESS WS, SS, `GEOSITE`/`GEOIP`. Enable **Rule mode** + System Proxy or TUN. |
| **macOS** | **Clash Verge Rev** or **ClashX Meta** | Mihomo YAML (`Clash Verge`) / Apple YAML (`ClashX Meta`) | Avoid legacy unmaintained `ClashX` (lacks VLESS/AnyTLS/Hy2; only receives SS fallback). |
| **iPhone / iPad** | **Shadowrocket** (primary) or **Stash** | Base64 URI list (`Shadowrocket`, no `Content-Disposition`) / Apple YAML (`Stash`) | On Shadowrocket, use **配置 (Config)** rule mode; nodes are pre-ordered for China Mobile stability. |
| **Android** | **FlClash** / **Clash Meta** / **v2rayNG** | Mihomo YAML (`FlClash`/`Clash Meta`) / Base64 (`v2rayNG`) | Supports all modern protocols and fake-ip DNS. |

## 3. Client Verification Checklist (After Every Server or Node Change)

1. **Server-side validation**:
   - Run `python3 scripts/validate_subscription.py /var/www/sub/clash-crosscloud.yaml` → must return `"ok": true`.
   - Confirm `nginx -t` passes before reloading Nginx.
2. **Windows / macOS Clash Verge**:
   - Refresh the subscription profile, confirm the traffic progress bar (`used / total` + expiry date) appears.
   - Switch to **Rule (规则)** mode and reload/select the profile.
   - Run latency test: verify priority nodes show green/blue latency.
   - Verify 1 mainland site (`baidu.com` / `bilibili.com`) logs `DIRECT` and 1 foreign site (`google.com` / `chatgpt.com`) logs the proxy group.
3. **iPhone Shadowrocket (Cellular 4G/5G, Wi-Fi OFF)**:
   - Refresh the opaque privacy URL directly over cellular data (no pre-existing VPN required).
   - Confirm traffic quota line (`↑ / ↓ / TOT / EXPIRE`) updates cleanly.
   - Run connectivity test and verify YouTube / Google / AI load smoothly on 5G.
