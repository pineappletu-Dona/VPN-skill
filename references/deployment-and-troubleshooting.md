# Zero-Downtime Deployment & Real-ISP Troubleshooting SOP

## 1. Zero-Downtime Server Retrofit / New VPS Deployment

Use `deploy/retrofit-modern-stack.sh` on Debian 12 (works both for retrofitting an existing Marzban VPS without downtime AND provisioning a brand-new Hong Kong VPS):

```bash
# Existing VPS retrofit (keeps Marzban intact):
sudo bash deploy/retrofit-modern-stack.sh

# New Hong Kong VPS with custom privacy domain (after Let's Encrypt cert or Cloudflare DNS):
sudo bash deploy/retrofit-modern-stack.sh --domain cdn.example.com --region HK --provider "DMIT HKG.EB"
```

What the script automates:
1. Configures `/etc/sysctl.d/99-codex-vpn-bbr.conf` (`fq`, `bbr`, `tcp_fastopen=3`, `tcp_mtu_probing=1`, 16MB buffers).
2. Installs latest `sing-box` binary and generates/preserves `/etc/codex-vpn/modern-stack.json` + `/etc/codex-vpn/sing-box.json` (`chmod 600`) with:
   - `VLESS + XTLS-Vision + Reality` (TCP 443, or auto-fallback 2443 if 443 busy unless `--takeover-443`)
   - `AnyTLS` (TCP 9443, padding scheme enabled)
   - `Hysteria2` (UDP 443, adaptive BBR — no fixed Brutal cap)
3. Validates with `sing-box check`, starts `crosscloud-singbox.service`, opens UFW ports if active.
4. Updates hardened Nginx configs (`crosscloud-tunnel`, `crosscloud-worker-origin`, `crosscloud-privacy-domain` if `--domain` + cert present, and runs `deploy/install.sh` for Marzban/Diagnostics `:8081` with `server_tokens off` and `/p` opaque proxy).
5. Registers nodes idempotently into `/var/lib/codex-vpn/control.sqlite3` via `server/register_retrofit_nodes.py` and regenerates subscriptions via `update-crosscloud-subscriptions`.
6. Prints the generated universal opaque privacy URL (`https://<domain-or-tunnel>/?<token>`).

## 2. Clean Cloudflare Anycast Edges for China Mobile

- Do **not** blindly use `104.16.230.132` on China Mobile (historically high loss/latency on South/Central CMCC).
- Verified CMCC-friendly Cloudflare Anycast edges configured in `update-crosscloud-subscriptions.py`:
  - `172.66.0.1` (`CrossCloud-CF-CMCC-1`)
  - `172.66.43.1` (`CrossCloud-CF-CMCC-2`)
  - `172.66.40.1` (`CrossCloud-CF-CMCC-3`)
- Avoid `*.workers.dev` as primary subscription/proxy host on China Mobile (subject to direct SNI TCP resets); use a custom domain or Cloudflare Tunnel HTTPS.

## 3. Accurate Real-ISP Testing on macOS (Avoiding `utun` False Positives)

When Clash Verge TUN mode is active on macOS, `utun4` (`198.18.0.1`) hijacks default routes and UDP/TCP port 53 DNS, making naive `ping` / `curl` test **through the active proxy** instead of the user's real ISP!

To measure **true direct China Mobile / local ISP performance** from macOS:
1. Resolve hostnames via AliDNS over the physical interface (`en0`):
   ```bash
   curl --interface en0 -sS "https://223.5.5.5/resolve?name=<HOST>&type=A"
   ```
2. Force `curl` onto `en0` with `--resolve`:
   ```bash
   curl --interface en0 --resolve "<HOST>:443:<RESOLVED_IP>" -sS -o /dev/null \
     -A "clash-verge/v2.5.10" \
     -w "HTTP=%{http_code} bytes=%{size_download} ttfb=%{time_starttransfer}s\n" \
     "https://<HOST>/?<TOKEN>"
   ```
3. For end-to-end proxy throughput tests bypassing local TUN, launch a temporary `verge-mihomo` config with `interface-name: en0` and test via its isolated local SOCKS port.

## 4. Live Privacy & Regression Verification Commands

Always run all 5 checks after deploying subscription changes:
1. **Browser stealth**: `curl -sS -D - -A "Mozilla/5.0 Chrome/131.0.0.0" "https://<HOST>/?<TOKEN>"` → expect `HTTP 200`, `Content-Length: 0`, no `Subscription-Userinfo`, `X-Robots-Tag: noindex`.
2. **Invalid token**: `curl -sS -i "https://<HOST>/?invalidtoken..."` → expect `HTTP 404`, `0 bytes`.
3. **Mihomo YAML**: `curl -sS -D - -A "clash-verge/v2.5.10" "https://<HOST>/?<TOKEN>"` → expect `HTTP 200`, `filename=Profile.yaml`, `Subscription-Userinfo`, `type: anytls`, `enhanced-mode: fake-ip`.
4. **Shadowrocket Base64**: `curl -sS -D - -A "Shadowrocket/3488" "https://<HOST>/?<TOKEN>"` → expect `HTTP 200`, no `Content-Disposition`, decodes to `vless://` / `anytls://`.
5. **Stash Apple YAML**: `curl -sS -A "Stash/2.6.0 Clash/1.18.0" "https://<HOST>/?<TOKEN>"` → expect `HTTP 200`, zero `type: anytls`, zero `GEOSITE,`.

## 5. Known Codebase Gotchas

- `deploy/install.sh` uses brace-aware `remove_location_blocks(...)` and `tests/test_nginx_installer.py` asserts `deploy/nginx-diagnostics.conf` preserves `sub_filter 'rules: []'`, `MATCH,♻️ Automatic`, `IP-CIDR,47.243.146.253/32,DIRECT,no-resolve`, and `proxy_set_header Accept-Encoding ""` inside `location /sub/`. Keep those intact.
- `node_registry.upsert_managed_node` preserves existing secret fields when omitted on update, so clearing non-secret optional fields (like `up_mbps`/`down_mbps` for Hysteria2 BBR) must be handled explicitly.
- Run `CODEX_VPN_STATE_DIR=/tmp/codex-vpn-test python3 -m unittest discover -s tests -v` + `bash -n deploy/retrofit-modern-stack.sh deploy/install.sh` + `node --check frontend/app/app.js` before every push.
