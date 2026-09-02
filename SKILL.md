---
name: crosscloud-proxy-ops
description: Validate and operate CrossCloud Clash/Mihomo subscriptions so mainland China uses DIRECT and foreign destinations use the proxy strategy. Use for server subscription checks, Windows/macOS onboarding, and routing diagnosis; never embed credentials.
---

# Crosscloud Proxy Ops

Use the server-generated Clash/Mihomo YAML as the canonical configuration. Client setup is an ingestion and verification task, not a second source of routing rules.

## Required behavior

- Keep `mode: rule`.
- Route private/local destinations and mainland China with `DIRECT` using `GEOSITE,cn` and `GEOIP,cn`.
- Keep a final `MATCH` rule targeting the selected CrossCloud strategy group for foreign destinations.
- Prefer Clash Verge/Mihomo YAML on Windows and macOS. URI-only subscriptions do not carry routing rules.
- Do not print, commit, or place server passwords, UUIDs, subscription tokens, or SSH credentials in generated files, logs, or instructions.

## Workflow

1. Validate the fetched subscription with `scripts/validate_subscription.py`; report only check results and rule names.
2. If rules are missing, inspect the server response and Nginx transformation before changing client settings. Client refresh cannot repair a server response.
3. After a server change, run `nginx -t`, reload Nginx, regenerate the canonical subscription, and fetch it again with compression disabled.
4. On each client, refresh or re-add the YAML, select rule mode, reload the profile, and verify a mainland and foreign connection in the connection log.
5. Treat TUN/system-proxy permissions and DNS/GeoData as platform-specific prerequisites; do not assume a Skill can grant them.

See [references/platform-checklist.md](references/platform-checklist.md) for the Windows/macOS handoff checklist.
