# China Mobile Routing, Hong Kong VPS Selection & Ordering Strategy

## 1. Real-World Routing Physics (Especially China Mobile / CMCC)

- **Why US East VPS (e.g., Buffalo NY) cannot reach 30–50ms**: Physical fiber round-trip time from mainland China to US East is ~200–250ms minimum. Worse, South/Central China Mobile international egress (`AS56045` / `AS9808`) heavily throttles or drops direct non-optimized US TCP/UDP traffic (observed 85–95% packet loss on direct US East, while Cloudflare clean Anycast edges `172.66.0.1` / `172.66.43.1` / `172.66.40.1` achieved 0% loss and ~16.5 Mbps from the same CMCC network).
- **How to achieve 30–50ms unthrottled all day on China Mobile**: The entry server **must be physically close to mainland China (Hong Kong, or Japan/Singapore)** AND have **China Mobile CMI / CMIN2 direct return routing**.

## 2. Live Benchmark Results (Measured Directly from Jiangxi China Mobile `en0`)

| Provider / Line | Live Ping / TCP Latency | Packet Loss | Verdict |
| :--- | :--- | :--- | :--- |
| **DMIT `HKG.EB` (Eyeball / CMI–CMIN2)** | **26.9–29.8ms ICMP / 33.6ms TCP** | **0%** | **Top pick** for pure overseas, zero-hassle, year-round stability. |
| **Alibaba Cloud Int'l HK ECS + CDT** | **24.5–44.9ms** | **0%** | **Best value always-in-stock** (200GB/month free CDT outbound traffic, up to 200Mbps unthrottled). |
| **US East VPS ↔ HK Backbone** | **210–221ms**, jitter `0.067ms` | **0%** | Ideal clean backbone for chaining AI-only egress from HK → existing US VPS. |
| **BageVM / Evoxt / VMISS / V.PS budget HK** | 108–444ms | 25–80% | **Eliminated** — non-CMI/detoured routing on China Mobile; do not buy. |

## 3. Recommended Ordering Strategy & Official Links

### Tier A: ¥45–¥60/month (Budget / Monthly Trial)

1. **ISIF Cloud (`HKG-CO` China Optimized)**
   - Portal / Order: https://cloud.isif.net/ and https://cloud.isif.net/order/ecs
   - Select: **Hong Kong (`HKG`) → `CO` (China Optimized)**; avoid standard international lines. Low-tier €6–€9.6/mo plans restock periodically. Accepts **Alipay & Visa**.
2. **YxVM (Hong Kong `Hyper` / `Volume` CMI Optimized)**
   - Portal / Store: https://yxvm.com/ and https://yxvm.com/cart.php
   - Select: **Hong Kong** CMI-optimized lines (\$3–\$6/mo when in stock); avoid non-optimized international Eco lines. Accepts **Alipay & Visa**.
3. **Alibaba Cloud International HK ECS + CDT (Always in Stock, 30ms Verified)**
   - International Portal (use `.com`, NOT `.cn`): https://www.alibabacloud.com/
   - HK ECS Order: https://ecs-buy-intl.alibabacloud.com/
   - CDT Free 200GB/mo Console: https://cdt.console.alibabacloud.com/
   - Mandatory config: Region **China (Hong Kong)**, cheapest `ecs.e-c1m1.large` or `ecs.t6`/`ecs.n4` (~ \$5–\$7/mo), OS **Debian 12**, Network **Pay-By-Traffic (按使用流量)** with **100–200 Mbps** peak bandwidth, then enable **CDT** immediately to activate **200 GB/month free non-mainland outbound traffic**. Requires **overseas/dual-currency Visa/Mastercard** (Alibaba Int'l does not accept domestic Alipay directly).

### Tier B: Pure Overseas, Set-and-Forget All Year (Best Stability)

4. **DMIT `HKG.EB` (Hong Kong Eyeball)**
   - Official Site / Store: https://www.dmit.io/ and https://www.dmit.io/cart.php
   - Select: **Hong Kong → Eyeball (`HKG.EB`)** — promo `HKG.EB.WEEv2` / `HKG.EB.INTRO` (~¥108/mo when restocked) or regular `HKG.EB.CORONA` / `HKG.EB.TINY` (450GB–1TB traffic, unthrottled).
   - **Critical Pitfall**: **NEVER buy `HKG.T1` (Tier 1)** — it lacks mainland return optimization. Accepts **Alipay, PayPal, Visa**.

## 4. Hong Kong + US AI Split-Routing Architecture

- **Problem**: Hong Kong IPs are blocked by OpenAI/ChatGPT, Claude, and Gemini, whereas US IPs are supported.
- **Solution (Zero Impact on Daily Speed or Existing US VPS)**:
  - **95% daily traffic** (Google, YouTube, GitHub, X, general web): Client → **HK VPS (30–40ms)** → Direct exit.
  - **5% AI traffic** (`openai.com`, `chatgpt.com`, `claude.ai`, `anthropic.com`, `gemini.google.com`, `googleapis.com` AI endpoints): Client → **HK VPS** → chained outbound to **existing US VPS** → Clean US exit (~240ms total, 0% loss over HK↔US backbone, negligible bandwidth impact on existing US quota).
  - **Large Downloads / 4K Overflow**: Optionally switch temporarily to direct US/CF node in Clash Verge to save HK CDT traffic, or upgrade HK entry seamlessly (e.g., to DMIT `HKG.EB`) without changing client URLs.

## 5. Overseas No-Filing Domain Strategy (No ICP Filing / No Domestic Real-Name)

- **Do NOT** buy proxy domains on domestic Alibaba/Tencent `.cn` registrars (requires domestic real-name verification). Hong Kong/overseas servers require **zero ICP filing**.
- Recommended overseas registrars (buy cheap `.xyz` / `.top` / `.site` / `.org`, \$1–\$10/yr):
  - **Spaceship** (cheapest first year, Alipay + Visa): https://www.spaceship.com/
  - **Porkbun** (transparent pricing, Alipay + Visa): https://porkbun.com/
  - **Cloudflare Registrar** (at-cost pricing, Visa): https://www.cloudflare.com/products/registrar/
- Point `A` record (e.g. `cdn.<domain>`) to the VPS IP (or Cloudflare Proxied / Tunnel) to serve `https://cdn.<domain>/?<opaque_token>` with automated Let's Encrypt TLS.
