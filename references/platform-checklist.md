# Cross-platform checklist

## Server

- Generate the canonical YAML after node or rule changes.
- Ensure Nginx account-subscription rewriting is active and response compression is disabled for the endpoint.
- Run `nginx -t` before reload; fetch the endpoint again and validate it.
- Keep secrets in the server/Marzban store, not in this skill or shared files.

## Windows and macOS

- Use the same Clash Verge/Mihomo YAML URL.
- Select `Rule` mode and reload the profile after refresh.
- Enable system proxy only when applications need it; enable TUN only with the platform's network-extension/admin permission.
- Confirm GeoData is available and DNS mode is compatible with domain rules.
- Verify one mainland destination reports `DIRECT / GeoSite(cn)` or `DIRECT / GeoIP(cn)`, and one foreign destination reports the CrossCloud strategy group.
- URI-only imports are node lists, not a substitute for the YAML routing policy.
