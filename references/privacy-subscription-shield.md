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
