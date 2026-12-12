# Privacy Subscription Shield & Anti-Probing Architecture

Modeled after commercial CDN-shielded opaque subscription endpoints (`https://cdn.example.org/?<opaque_blob>`), implemented in `Codex-VPN/backend/diagnostics_server.py`, `deploy/retrofit-modern-stack.sh`, `deploy/nginx-diagnostics.conf`, and Web UI (`frontend/app/`).

## 1. Six Layers of Protection

1. **Zero-Keyword Opaque URL**:
   - Format: `https://<custom_domain_or_tunnel>/?<512-bit-urlsafe-base64-token>` (direct IP backup: `http://<vps>:8081/p?<token>`).
   - No `/sub/`, `clash`, `vpn`, `crosscloud`, `yaml`, `mobile`, or `format=` parameter anywhere in the URL.
   - Per-platform pinned backup tokens are deterministically derived via `HMAC-SHA384(master_token, "crosscloud-sub-v1:<profile>")` — still 100% opaque with zero plaintext query keys, and all rotate simultaneously when `master_token` rotates.
2. **Anti-Browser / Anti-Crawler / Anti-Scanner Stealth Shield (`require_client_ua=1`)**:
   - Requests with valid token from web browsers (`Mozilla/5.0`, Chrome, Safari, WeChat `MicroMessenger`), crawlers (`Googlebot`), or CLI scanners (`curl`, `python-requests`, `wget`, empty UA) receive **`HTTP 200 OK` with `0 bytes` empty `text/plain` body**, `X-Robots-Tag: noindex, nofollow, noarchive`, `Cache-Control: no-store, no-cache, must-revalidate, private`, `Referrer-Policy: no-referrer` — **and NO `Content-Disposition` or `Subscription-Userinfo` headers**.
3. **Single-URL Multi-Platform Auto-Adaptation**:
   - Recognized proxy `User-Agent` matching order (order matters — Stash includes `Clash` in its UA!):
     1. `stash`, `clashx meta`, `clashx.meta`, `clashx-meta` → `apple` YAML (no `anytls`, no `GEOSITE`)
     2. `clash-verge`, `clashverge`, `mihomo`, `clash.meta`, `flclash`, `nyanpasu`, `clashparty`, `clashmi`, `openclash`, `gui.for.clash`, `clash-rev` → `mihomo` YAML
     3. `clashx` (non-Meta) → `clash-legacy` YAML (SS only)
     4. `shadowrocket`, `quantumult`, `loon`, `surge`, `v2rayn`, `v2rayng`, `v2box`, `foxray`, `streisand`, `karing`, `hiddify`, `sing-box`, `nekobox`, `nekoray`, `happ/`, `egern`, `v2ray` → `base64` mobile URIs
     5. Generic `clash` → `mihomo` YAML
4. **Neutral Metadata & Server Fingerprint Hardening**:
   - YAML `Content-Disposition` uses neutral configurable `profile_name` (default `Profile.yaml`, zero brand/VPN strings); Base64 omits `Content-Disposition`.
   - Nginx sets `server_tokens off;` across all server blocks (hides `nginx/x.y.z` version).
   - `/robots.txt` returns `User-agent: *\nDisallow: /` with `X-Robots-Tag: noindex, nofollow, noarchive`.
5. **Constant-Time Verification, Brute-Force Throttling & Instant Token Rotation**:
   - Uses `hmac.compare_digest` against all 5 tokens (master + 4 derived).
   - Invalid/missing tokens return neutral empty `404` (`0 bytes`, no JSON error body).
   - Tracks invalid guesses per real client IP (honoring `CF-Connecting-IP` → `X-Real-IP` → socket IP); caps at 40 failures per 5 minutes.
   - `POST /api/privacy-subscription/rotate` rotates the 512-bit master token immediately; admin audit logs record only `token_fingerprint` (`sha256[:12]`), **never** the raw token.
6. **Legacy Public Path Kill-Switch (`legacy_public_sub_enabled`)**:
   - Nginx `crosscloud-tunnel` proxies every `/sub/*` path through `127.0.0.1:18181/public-sub/...` and sets `location /sub/ { return 404; }` (no raw static `alias` bypass).
   - Setting `legacy_public_sub_enabled=0` via Web UI or `PUT /api/privacy-subscription` immediately turns all unauthenticated `/sub/clash.yaml`, `/sub/clash-crosscloud.yaml`, `/sub/clash-apple.yaml`, `/sub/clash-legacy.yaml`, `/sub/crosscloud.txt`, `/sub/mobile.txt` into empty `404`.

## 2. Admin API & Migration SOP

- **Inspect config**: `GET /api/privacy-subscription` (authenticated; also embedded in `GET /api/nodes`).
- **Update policy**: `PUT /api/privacy-subscription` with `{require_client_ua, legacy_public_sub_enabled, custom_domain, profile_name}` (`custom_domain` rejects raw IPs).
- **Rotate leaked link**: `POST /api/privacy-subscription/rotate`.
- **Zero-downtime migration**:
  1. Deploy update (keeps `legacy_public_sub_enabled=1` initially).
  2. Paste the single opaque URL into Windows Clash Verge, macOS Clash Verge, and iPhone Shadowrocket; confirm all 3 refresh cleanly.
  3. Toggle OFF `兼容旧无密公开路径 /sub/*` in Web UI → verify old `/sub/*` URLs return `404` while opaque URL returns `200`.

## 3. Production Host, TLS & Nginx Hardening Checklist (Real-World Audit Lessons)

Always verify these 8 host/edge controls after deploying a custom privacy domain — leaving any one open can undermine the opaque URL shield:

1. **Never serve subscriptions on plaintext HTTP `:80`**:
   - Keep `:80` strictly for `location ^~ /.well-known/acme-challenge/` (Let's Encrypt renewal) and `location / { return 444; }`. Never proxy `location = /` to `/public-sub/opaque` on port 80, or a mistyped `http://` client leaks the 512-bit token and full YAML in cleartext.
2. **Reject raw-IP / wrong-SNI HTTPS probes (`ssl_reject_handshake on`)**:
   - Add `server { listen 443 ssl default_server; server_name _; access_log off; ssl_reject_handshake on; }` (and the same for admin `:8443` + `return 444;` on `:80`). Any Shodan/Censys/FOFA scanner hitting `https://<vps-ip>:443` or `:8443` gets `TLSV1_UNRECOGNIZED_NAME` and never sees your certificate CN or admin login page.
3. **Disable Nginx `access_log` on opaque subscription & admin vhosts**:
   - Default `/var/log/nginx/access.log` records the full `GET /?<512-bit-token>` query string in plaintext on disk. Set `access_log off;` on every subscription/admin `server` block and truncate existing logs.
4. **Watch out for Nginx's `add_header` inheritance trap**:
   - Defining `add_header Cache-Control "no-store" always;` inside a `location` block **wipes out** all parent `server`-level `add_header` directives (`X-Robots-Tag`, `Referrer-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `HSTS`). Repeat the full security header set inside every `location` that uses `add_header`, and pair with `proxy_hide_header` on upstream proxy locations to avoid duplicate headers. Also add `<meta name="robots" content="noindex, nofollow, noarchive">` and `<meta name="referrer" content="no-referrer">` in `<head>`.
5. **Nginx per-IP rate limiting + modern `http2 on;`**:
   - Add `/etc/nginx/conf.d/crosscloud-ratelimit.conf` with `limit_req_zone` on admin login (`5r/m`, `burst=10`) and subscription root (`30r/m`, `burst=40` — generous for CGNAT multi-device refresh, blocks scanner floods). Use `listen 443 ssl; http2 on;` (zero deprecation warnings on Nginx 1.25+).
6. **Tighten sensitive state file permissions (`0700` / `0600`)**:
   - Keep `/var/lib/codex-vpn` (`700`), `control.sqlite3` / `history.sqlite3` (`600`), `/etc/codex-vpn/sing-box.json` (`600`), and `/var/www/sub` (`700`/`600`, since Nginx proxies to the root-owned backend rather than reading static files as `www-data`).
7. **Eliminate unnecessary public listeners & cap log retention**:
   - Disable `systemd-resolved` LLMNR/mDNS (`LLMNR=no`, `MulticastDNS=no` in `/etc/systemd/resolved.conf.d/10-disable-llmnr.conf`) to close public port `5355`.
   - Cap `systemd-journald` (`SystemMaxUse=100M`, `MaxRetentionSec=7day`) so connection/auth logs expire automatically.
8. **UFW allowlist + Debian 12/13 `fail2ban` (`backend = systemd`)**:
   - Debian 12/13 omits `/var/log/auth.log` by default, causing stock `fail2ban` to crash with `Have not found any log file for sshd jail`. Always install `python3-systemd` and set `backend = systemd` in `/etc/fail2ban/jail.local` (`maxretry = 5`, `findtime = 10m`, `bantime = 1h`, `bantime.increment = true`).
   - Enable `ufw` (`default deny incoming`, `default allow outgoing`) **only after** explicitly allowing every active port (`22/tcp`, `80/tcp`, `443/tcp`, `443/udp`, `2443/tcp`, `8443/tcp`, `9443/tcp`). Always install SSH public keys without disabling password login unless explicitly confirmed by the operator.
