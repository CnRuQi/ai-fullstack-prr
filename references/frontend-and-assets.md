# Frontend Engineering Hygiene, Performance & Visual IP Audit

Reference module for **Layer 1 (Code & Asset Hygiene)**, **Layer 3 (HTTP Headers)**, and **Layer 6 (Accessibility & SEO)** of `ai-fullstack-prr`.

---

## 1. Dead Code Cleanup, Bundle Slimming & Source Map Blocking

AI coding assistants routinely generate new components across chat turns instead of editing existing ones, leaving orphan files, unused exports, and stale `package.json` dependencies.

- **Why ESLint is insufficient**: ESLint inspects single files and cannot prove whether an `export` or utility file is referenced elsewhere. Both `depcheck` and `ts-prune` were archived in 2025.
- **Standard JS/TS whole-repo tool — `Knip`** (reported to have removed ~300k redundant lines at Vercel):
  1. Run production dependency-graph scan (ignores test-only references):
     ```bash
     npx knip --production
     ```
  2. **Fix Unlisted / Ghost Dependencies first** (packages imported in code but omitted from `package.json`—upstream transitive changes break production builds unexpectedly).
  3. Clean unused dependencies and dead files incrementally, inspecting `git diff` before every commit:
     ```bash
     npx knip --fix --fix-type dependencies
     ```
  4. When using AI coding assistants for refactoring, optionally connect `@knip/mcp` so active vs. dead symbols are visible before edits.
- **Tree-shaking & Barrel File Traps**:
  - Tree-shaking only works on static ES Modules. Audit heavy CJS dependencies:
    - Replace `lodash` (~72 KB) with ESM `lodash-es` (~4 KB).
    - Replace `moment.js` with `dayjs` (~2 KB).
  - Audit large barrel files (e.g., `components/index.ts`): if any re-exported module has top-level side effects and `package.json` omits `"sideEffects": false` (or `["*.css"]`), bundlers conservatively retain the entire module tree (and dev mode skips tree-shaking—splitting a barrel file in a documented React/Next.js case cut dev chunk size from 552 KB to 64 KB, an 88% reduction).
- **Bundle Visualization, Budgets & Compression**:
  - Inspect bundle trees with `rollup-plugin-visualizer` (Vite/Rollup) or `webpack-bundle-analyzer` (Webpack).
  - Enforce CI bundle budgets via `size-limit` or `bundlesize`.
  - Enable **Brotli** compression in production (a typical 500 KB JS bundle compresses ~70% to ~150 KB with Gzip, and ~76% to ~120 KB with Brotli).
- **Block Production Source Map Leaks (P0 Blocker)**:
  - Never deploy public `.map` files or `//# sourceMappingURL=` comments to CDN, OSS, or public containers—any visitor can reconstruct unminified TypeScript source and internal business logic via DevTools.
  - Configure Vite/Webpack with `hidden-source-map` (generates `.map` without appending `sourceMappingURL`), upload `.map` files privately during CI to Sentry or Alibaba Cloud ARMS for stacktrace symbolication, and **delete all `.map` files from public deployment artifacts**.

---

## 2. Commercial Font Legal Boundaries & Subsetting

Never equate OS-bundled personal display rights with commercial web distribution or graphic embedding rights.

### Legal Matrix (e.g., Microsoft YaHei / `微软雅黑`, owned by Founder Electronics)

| Usage Pattern | Legal Risk | Production Rule |
| :--- | :--- | :--- |
| **Declarative system fallback** (`font-family: "Microsoft YaHei", sans-serif;`, no font file hosted or shipped) | Conventional low risk (industry practice treats local OS rendering as non-distribution) | Allowed as fallback; conservative commercial sites should still prefer a pure generic system stack or open-source fonts. **Never** screenshot a YaHei-rendered page for commercial ads/posters. |
| **Self-hosted `@font-face` / CDN font file** (`微软雅黑`, `苹方`, non-free `方正` fonts) | **P0 Infringement** | **STRICTLY FORBIDDEN.** Uploading or serving OS-licensed font files from your server/CDN violates license scope. |
| **Embedded in banners, product images, PDFs, or promo videos** | **P0 Infringement** | **STRICTLY FORBIDDEN.** Rasterizing or embedding unlicensed fonts into marketing or exported media triggers demand letters. |

### Safe Commercial Alternatives & Subsetting Workflow

- **Preferred open/free-commercial CJK fonts**:
  - **Noto Sans CJK / Noto Serif CJK** (`思源黑体` / `思源宋体`, Google & Adobe, SIL OFL).
  - **LXGW WenKai** (`霞鹜文楷`, SIL OFL—strictly respect its **Reserved Font Name** clause: modified derivatives cannot retain `"霞鹜"` / `"LXGW"` without written permission).
  - **Alibaba PuHuiTi 3.0** (`阿里巴巴普惠体 3.0`, Simplified & Traditional CJK, official free commercial license).
  - **HarmonyOS Sans caution**: Governed by the *HarmonyOS Sans Fonts License Agreement*, which allows free commercial use and app embedding but forbids glyph modification and **"standalone redistribution of font files"**. Hosting unpacked files as a public Webfont carries legal ambiguity around "standalone redistribution"—retain copyright notices and obtain legal sign-off, or default to Noto/OFL fonts for web hosting.
- **Mandatory Font Slimming Pipeline** (full CJK fonts are 5–15+ MB):
  1. Strip unused weights (e.g., drop Light/Heavy if only Regular & Bold are used).
  2. Convert to Brotli-compressed **WOFF2**.
  3. Subset by content type:
     - **Static UI copy** (headings, nav, buttons): extract only used glyphs into a tiny single WOFF2 using `subset-font` or Python `fonttools` (`pyftsubset` + `brotli`).
     - **Dynamic content** (blogs, UGC): use `cn-font-split` (Chinese Webfont Project) at build time to slice by `unicode-range` for on-demand browser fetching.
  4. Apply `font-display: swap` or `optional`, and remove unused Google Fonts `<link rel="preconnect">`, `preload`, and stylesheet tags.

---

## 3. Visual Asset IP Traps (Icons, Stock Photos, AI Imagery)

Audit all three visual asset sources before commercial release:

1. **UGC Icon Platforms (`iconfont.cn`)**: `iconfont.cn` is a user-uploaded UGC marketplace without substantive IP vetting and frequently contains third-party brand logos or copyrighted vectors. Inventory all site icons and replace with single-license open-source icon sets (e.g., `Lucide`—verify the repo root `LICENSE`) or in-house SVGs.
2. **Free Stock Photos (Unsplash, Pexels, Pixabay)**: Free commercial / CC0 licenses **do not waive portrait rights (likeness) or third-party trademarks**, regardless of image size (even a 100×100 thumbnail constitutes reproduction). Audit all imagery, replace identifiable faces or brand marks lacking model/property releases, and archive dated screenshots of the source license terms at download time.
3. **AI-Generated Visuals (Dual Risk)**:
   - **Infringement risk**: Shipping AI outputs resembling protected IP or recognizable trademarks creates commercial liability (per the Hangzhou Intermediate Court Dec 2024 *Ultraman AI* appellate duty-of-care standard).
   - **Ownership / copyrightability risk**: Pure AI outputs lacking human creative authorship are uncopyrightable (US Copyright Office Jan 2025 report; Beijing Internet Court Sept 2025 *Cat Crystal Pendant* ruling rejecting retroactive simulation without original generation logs; Shanghai Huangpu Court Nov 2025 *Blue Butterfly* ruling denying copyright for simple keyword prompts). Retain full prompts, seeds/parameters, and human curation/editing logs if claiming proprietary IP.
   - **China mandatory labeling**: Public-facing AI-generated synthetic content in China must carry explicit visible marks under the *Measures for Labeling AI-Generated Synthetic Content* (effective Sept 2025).

---

## 4. HTTP Security Response Headers Baseline (2026)

A benchmark cited across security blogs (Tenzai Security testing 15 apps built by 5 major AI coding tools) found 69 vulnerabilities across all 15 apps, with **0 enabling CSRF protection** and **0 configuring HTTP security headers**.

Verify headers at the reverse proxy (Nginx/Apache/CDN) or gateway across **200 pages, 301/404 error responses, and API endpoints**:

| Header | 2026 Production Baseline | Defense & Rollout Caveat |
| :--- | :--- | :--- |
| **`Content-Security-Policy` (CSP)** | `default-src 'self'; script-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'; frame-ancestors 'self'; form-action 'self'` *(upgrade `'unsafe-inline'` to per-request `nonce`)* | Mitigates XSS & clickjacking. **Never** enforce strict CSP cold—deploy `Content-Security-Policy-Report-Only` for 1–2 weeks first to verify analytics/payment scripts. |
| **`Strict-Transport-Security` (HSTS)** | `max-age=63072000; includeSubDomains; preload` | Forces HTTPS for 2 years. `includeSubDomains` and `preload` are **hard to reverse**—enable only after confirming every subdomain is permanently HTTPS-only. |
| **`X-Content-Type-Options`** | `nosniff` | Blocks MIME sniffing so non-script files cannot execute as JS. Zero side effects; always enable. |
| **`X-Frame-Options`** | `DENY` *(or `SAMEORIGIN` if same-origin framing required)* | Legacy browser fallback for CSP `frame-ancestors`; blocks clickjacking. |
| **`Referrer-Policy`** | `strict-origin-when-cross-origin` | Sends origin-only cross-origin and omits referrer on HTTPS→HTTP downgrade; prevents URL token/path leakage. |
| **`Permissions-Policy`** | `camera=(), microphone=(), geolocation=(), payment=(), usb=(), browsing-topics=()` | Denies sensitive hardware/privacy APIs by default; relax only explicitly required origins to `self`. |
| **`X-XSS-Protection`** | `0` *(or omit)* | OWASP warns legacy browser XSS auditors introduce vulnerabilities; rely on CSP instead. |
| **CORS Policy** | Strict `allow_origins` & `allow_methods` allowlists | **Never** combine `Access-Control-Allow-Credentials: true` with wildcard `*`. |

---

## 5. Core Web Vitals (2026), Accessibility & Launch SEO Hygiene

- **Core Web Vitals 2026** (measured at **p75** over a 28-day rolling real-user window; Sept 2026 CrUX across 18M+ sites showed only 55.9% passing all three—53% mobile vs. 61% desktop):
  - **LCP** (Largest Contentful Paint) `<= 2.5 s`
  - **INP** (Interaction to Next Paint, replaced FID in Mar 2024) `<= 200 ms`
  - **CLS** (Cumulative Layout Shift) `<= 0.1`
  - **Top 3 pre-launch fixes**:
    1. Declare explicit `width` and `height` (or CSS `aspect-ratio`) on all images and embeds to prevent CLS.
    2. Set `fetchpriority="high"` on the above-the-fold hero image and **never** apply `loading="lazy"` to it.
    3. Defer or trim third-party chat/analytics scripts to protect INP; collect real-user telemetry via `web-vitals` rather than sacrificing real features for a synthetic Lighthouse 100.
- **Launch SEO & Basic UX Hygiene**:
  - Strip all staging `noindex` meta tags and `X-Robots-Tag: noindex` headers (note: `robots.txt` blocks crawling, **not** existing search indexation).
  - Update `sitemap.xml` and `<link rel="canonical">` to the final production domain.
  - Verify Favicon, Open Graph / social preview tags, keyboard/semantic accessibility (`eslint-plugin-jsx-a11y`), and friendly global error / `404` fallback pages.
