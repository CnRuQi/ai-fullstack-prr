# ai-fullstack-prr

> **Six-layer Production Readiness Review (PRR) gate & deterministic pre-flight scanner for AI-assisted and full-stack web/API launches.**

[![Version](https://img.shields.io/badge/version-v1.0.0-blue.svg)](#安装方式)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![Standard: Agent Skills](https://img.shields.io/badge/standard-Agent%20Skills-purple.svg)](#安装方式)
[![Python 3 Zero-Dep](https://img.shields.io/badge/preflight__scan.py-Python%203%20Zero--Dep-3776AB.svg)](#3-零依赖静态预检脚本)

---

## 定位与背景

AI辅助编写的代码往往具备极高的语法正确率，但在真实公网发布或商业化上线前，仍频繁隐藏安全越权、BaaS RLS 配置错误、TOCTOU 并发竞态、商用字体/素材版权侵权、开源许可证污染、幻觉依赖包投毒（Slopsquatting）、未锁定 CI Action 供应链攻击以及缺失备份恢复演练等高危缺陷。

`ai-fullstack-prr` 是一款面向 **AI编程项目与全栈 Web/API 服务** 的生产就绪评审（Production Readiness Review, PRR）Agent Skill。它通过「**零依赖确定性静态预检 + 6层纵深防御门禁 + 按需加载专题参考 + 不可委托的人工签字红线**」的组合机制，帮助开发团队在正式发布前建立可验证、可追溯、反走过场的上线质量闸门。

---

## 核心能力与工作流

### 1. 四种调用模式

| 模式 | 触发方式 | 作用域与变更边界 |
| :--- | :--- | :--- |
| **`audit`**（默认） | 未指定模式或明确要求审计/检查 | **严格只读**。运行 `scripts/preflight_scan.py`、核查配置与代码，输出分级审计报告；仅在明确请求或授权时生成 `docs/prr-checklist.md`。绝不修改业务代码或安装依赖。 |
| **`harden`** | 要求修复、加固或整改发现项 | 仅执行确定性的 Tier 1 与安全 Tier 2 修复（如补齐安全响应头、关闭 `DEBUG=True`、清除公开 Source Map 与静默异常捕获等）。遇到数据库结构、鉴权、支付、依赖变更或生产密钥等 Tier 3 红线时必须暂停并请求人工批准。 |
| **`ci-gates`** | 要求搭建或加固 CI/CD 上线门禁 | 生成或加固工作流配置：强制所有第三方 GitHub Action 锁定至 40位 Commit SHA、使用 `npm ci`、集成 Knip/Vulture/Gitleaks/Semgrep/Trivy/OSV/Syft，并规避受 `CVE-2026-33634` 影响的 Trivy 版本区间与 `pull_request_target` 提权风险。 |
| **`prr`** | 要求准备 PRR 评审包、上线签字或演练 | 生成 `docs/prr-review-pack.md`、`docs/prr-checklist.md`、预发回滚/隔离恢复演练步骤，以及保留 `[HUMAN SIGN-OFF REQUIRED]` 未填签字槽位的书面 Go/No-Go 评审模板。 |

### 2. 五步标准化执行流

```text
Step 0: 作用域分级 + 确定性静态预检 (python scripts/preflight_scan.py <repo-root> --json)
   │
   ▼
Step 1: 按需条件加载参考文档 (仅加载匹配技术栈、目标市场与模式的 references/*.md)
   │
   ▼
Step 2: 6层纵深防御评估 + Tier 1–3 变更风险分级 (明确区分自动门禁与人工不可委托红线)
   │
   ▼
Step 3: 执行模式专属动作 (audit / harden / ci-gates / prr)
   │
   ▼
Step 4: 反合理化终检与红线拦截 → 按标准 5段式输出契约交付报告
```

- **6层纵深防御体系**：
  1. **代码与资源卫生**（死代码、打包预算、阻断公开 `.map`、商用字体/图标/图库/AI图片 IP 溯源、去除无意义 AI 注释与代码重复）
  2. **供应链与开源许可**（SBOM、多语言 GPL/AGPL/SSPL 拦截、`npm ci`、Slopsquatting 防御与行为防火墙）
  3. **深度安全扫描与 CI 自保**（密钥/SAST/SCA/行为防火墙/DAST 5层互补扫描、40位 SHA 锁定 GitHub Actions、OWASP ASVS 5.0 与 LLM Top 10:2025）
  4. **API 与数据隔离**（FastAPI/Spring/GraphQL/Go/Django/Nginx/Next.js 调试入口收敛、Supabase/Firebase RLS 外部实测、TOCTOU 并发锁与 A10 Fail-Closed 异常处理）
  5. **运维、演练与可观测性**（环境凭据物理隔离、Expand-Contract 零停机迁移、RPO/RTO 隔离恢复实操演练、SRE 黄金指标、PII 日志脱敏、真实健康探针与蓝绿/金丝雀发布）
  6. **法规合规与独立签字**（中国大陆 ICP/公安备案/B2/网信办 AI 备案/PIPL，以及全球 GDPR/CCPA/EU EAA/CRA/EU AI Act；强制非主要作者主持 1小时 PRR 并书面签发 `Go / No-Go / Go with dated conditions`）
- **反合理化硬红线与证据优先原则**：严禁 AI 代理代签 `Go` 结论、严禁将未执行的外部工具标记为 `PASS`（必须标注 `NOT RUN`）、严禁将 `USING (true)` 视作安全 RLS，也严禁批量为每个函数生成流水账式注释。
- **固定 5段式输出契约**：每次报告均按「作用域与分级 → 确定性静态预检摘要 → 分级发现表（P0/P1/人工红线）→ 验证矩阵 → 模式动作与人工签字项」顺序输出，并自动对齐用户当前对话语言（中文或英文）。

### 3. 零依赖静态预检脚本

仓库内置 [scripts/preflight_scan.py](./scripts/preflight_scan.py)，仅使用 Python 3 标准库（零第三方依赖），可由 Agent 自动调用，也可在本地或 CI 中独立运行：

- **技术栈识别**：自动检测 `frontend`、`node_backend`、`nextjs`、`graphql`、`supabase_baas`、`llm_ai`、`python`、`java_spring`、`go`、`rust`、`sql_migrations`、`docker`、`github_actions`、`nginx` 共 14类技术栈信号，并自动推荐需要加载的 `references/*.md`。
- **内置 26条静态检测规则**（17条 P0 阻断规则 + 9条 P1 建议规则）：覆盖公开 `.map` 文件与打包配置、`@font-face` 商用系统字体托管、`noindex` 残留、CORS `*`+`credentials`、客户端 `NEXT_PUBLIC_`/`VITE_` 密钥与 `service_role` 泄漏、`DEBUG=True`/Spring Actuator `*`/Go `pprof`/FastAPI 默认 `/docs`/GraphQL Introspection/JWT `alg=none`/Nginx `autoindex`、硬编码密钥模式、RLS `USING (true)` 与未启用 RLS 的 `CREATE TABLE`、破坏性非零停机 SQL DDL、JS/TS/Python 静默异常吞没、缺失 Lockfile、`npm install` 误用、Docker `:latest` 浮动标签、高风险 Copyleft 依赖（`--enable-gpl`/`iText`/`minio`），以及 GitHub Actions 未锁定 40位 SHA、`pull_request_target` 提权和受 `CVE-2026-33634` 影响的 Trivy/LiteLLM 版本。

---

## 目录结构

```text
ai-fullstack-prr/
├── .gitignore                                  # 忽略 Python 缓存、系统元数据与临时文件
├── LICENSE                                     # MIT 开源许可证
├── README.md                                   # 项目说明文档
├── SKILL.md                                    # Agent Skill 主指令（模式、5步流、6层门禁、红线与输出契约）
├── references/                                 # 按需条件加载的 7份专题参考模块
│   ├── backend-data-and-concurrency.md         # 后端调试入口收敛、BaaS RLS 实测、TOCTOU 并发与 A10 异常处理
│   ├── compliance-cn-and-global.md             # 中国大陆（ICP/公安/B2/网信办/PIPL）与欧美（GDPR/CCPA/EAA/CRA/AI Act）合规
│   ├── frontend-and-assets.md                  # Knip 死代码、Source Map 阻断、字体/图标/图库/AI图片 IP、安全响应头与 CWV/SEO
│   ├── maintainability-and-testing.md          # Why 注释准则、去重与复杂度、Vulture 跨文件死代码、反同义反复测试
│   ├── ops-migration-and-release.md            # 环境隔离、Expand-Contract 零停机迁移、RPO/RTO 恢复演练、可观测性与发布策略
│   ├── prr-and-checklists.md                   # T-90~T+30 倒排计划、1小时 PRR 协议、分级 P0/P1 总表与人工签字模板
│   └── supply-chain-and-security.md            # 开源协议雷区、SBOM、5层漏洞扫描、Slopsquatting 防御、CI SHA 锁定与 OWASP 双基准
└── scripts/
    └── preflight_scan.py                       # 零依赖 Python 3 静态预检脚本（14类技术栈识别 + 26条规则）
```

---

## 触发场景

**适用场景**：

- AI 辅助开发或全栈 Web/API 项目准备公网发布、商业化上线或重大版本部署前的全面自查
- 审计前端资源版权（字体/图标/图库/AI生图）、Source Map 泄漏、HTTP 安全响应头与 SEO/CWV
- 排查后端框架调试入口、Supabase/Firebase RLS 权限边界、支付/配额 TOCTOU 并发竞态
- 治理开源许可证（GPL/AGPL/SSPL/FFmpeg/Redis/iText）、生成 SBOM、防御 Slopsquatting 与加固 GitHub Actions CI 供应链
- 准备零停机数据库迁移方案、备份恢复与回滚演练，或核查中国大陆及欧盟/美国上线合规
- 组织生产就绪评审（PRR）并生成带人工签字位的评审包与验收清单

**典型触发词**：`AI编程上线前检查`、`生产就绪评审`、`全栈上线自查`、`PRR门禁`、`production readiness review`、`launch gate`。

---

## 安装方式

本 Skill 遵循通用的 **Agent Skills** 目录规范（目录内包含 `SKILL.md` 及配套 `references/`、`scripts/`），支持从 GitHub Releases 下载 `.zip` / `.skill` 压缩包，或通过 `git clone` 安装。

### 方式一：Antigravity

- **全局安装**（所有工作区生效）：将 `ai-fullstack-prr/` 目录放置到 `~/.gemini/config/skills/ai-fullstack-prr/`。
- **项目级安装**（仅当前仓库生效）：将 `ai-fullstack-prr/` 目录放置到 `<project-root>/.agent/skills/ai-fullstack-prr/`。

```bash
# 示例：解压 Release 压缩包至 Antigravity 全局技能目录
unzip ai-fullstack-prr-v1.0.0.zip -d ~/.gemini/config/skills/
```

### 方式二：Claude Code

- **全局安装**：将 `ai-fullstack-prr/` 目录放置到 `~/.claude/skills/ai-fullstack-prr/`。
- **项目级安装**：将 `ai-fullstack-prr/` 目录放置到 `<project-root>/.claude/skills/ai-fullstack-prr/`。

```bash
# 示例：解压 Release 压缩包至 Claude Code 全局技能目录
unzip ai-fullstack-prr-v1.0.0.zip -d ~/.claude/skills/
```

### 方式三：Agent Skills 通用标准

任何兼容 Agent Skills 规范的客户端或 CLI（如 `~/.agents/skills/` 或 `.agents/skills/`），只需将完整的 `ai-fullstack-prr/` 目录解压至对应技能根目录，确保 `<skills-root>/ai-fullstack-prr/SKILL.md` 存在即可；支持直接导入 `.skill` 包的客户端可直接加载 `ai-fullstack-prr-v1.0.0.skill`。

> **运行环境要求**：静态预检脚本 `scripts/preflight_scan.py` 需要本地具备 **Python 3.9+**（零第三方依赖，无需 `pip install`）。

---

## 使用示例

### 在 AI 编程助手中触发（4种模式）

```text
# 1. 默认只读审计模式（audit）
用 ai-fullstack-prr 对当前项目做一次商业 SaaS 上线前只读审计，目标市场为中国大陆和欧盟。

# 2. 定向加固模式（harden）
进入 ai-fullstack-prr 的 harden 模式，修复本次审计中的 Tier 1 和安全 Tier 2 问题，涉及数据库和鉴权的 Tier 3 项先列出方案不要改动。

# 3. CI/CD 门禁搭建模式（ci-gates）
用 ai-fullstack-prr 的 ci-gates 模式为当前仓库加固 GitHub Actions 上线检查工作流，确保所有第三方 Action 锁定到 40位 Commit SHA。

# 4. 生产就绪评审包模式（prr）
用 ai-fullstack-prr 的 prr 模式生成上线前 PRR 评审包、检查清单和预发回滚演练步骤。
```

### 独立运行零依赖静态预检脚本

```bash
# 输出易读文本摘要
python scripts/preflight_scan.py /path/to/your-project

# 输出结构化 JSON（供 Agent 或自动化流水线消费）
python scripts/preflight_scan.py /path/to/your-project --json

# 作为 CI 阻断门禁：若存在任意 P0 发现项则返回退出码 2
python scripts/preflight_scan.py /path/to/your-project --fail-on-p0

# 自定义最大扫描文件数（默认 5000）
python scripts/preflight_scan.py /path/to/your-project --max-files 10000 --json
```

---

## 开源许可证

本项目基于 [MIT License](./LICENSE) 开源发布。`Copyright (c) 2026 CnRuQi`。
