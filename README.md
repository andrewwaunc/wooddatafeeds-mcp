# wooddatafeeds-mcp

Official Model Context Protocol (MCP) server for **Wood Data Feeds** AWS Marketplace APIs and free public-intelligence feeds. Give Claude Desktop, Cursor, Antigravity, VS Code, or any MCP-compatible AI agent live access to 11 tools across 5 APIs:

- **TLS/SSL & HTTP Security Headers Grader API** *(Free 20/hr preview without an API key)*: Passive 0–100 (`A+` to `F`) grading across TLS 1.2/1.3, certificate expiry, HTTP->HTTPS redirects, HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, COOP, and `security.txt`.
- **Federal Contracts (`USAspending.gov`) & IRS 990 Nonprofit API** *(Free 20/hr preview without an API key)*: Live federal prime contracts & grants by recipient plus IRS Form 990 nonprofit revenue, expenses, assets, liabilities, and PDF links.
- **Company Public Records API** *(First 50 lookups/month free)*: Live SEC EDGAR Form D private fundraises, federal lobbying disclosures (`lda.gov`), and ClinicalTrials.gov pipelines.
- **Email Domain Security Check API** *(First 100 checks/month free)*: Passive 0–100 (A–F) security grading across SPF, DKIM, DMARC, MX, MTA-STS, TLS-RPT, BIMI, and DNSSEC.
- **Website Tech Stack Lookup API** *(First 100 lookups/month free)*: Detect 7,700+ web technologies (CMS, ecommerce, analytics, JS frameworks, CDN, hosting, email) with `robots.txt` compliance.

## Quick Install (`uvx`)

Add `wooddatafeeds-mcp` to your MCP client configuration (Claude Desktop, Cursor, Antigravity, or VS Code). Out of the box (even with zero keys), `check_tls_security_headers`, `lookup_federal_contracts`, `lookup_nonprofit_990`, `lookup_govcon_nonprofit_profile`, and `check_wooddatafeeds_status` work immediately:

```json
{
  "mcpServers": {
    "wooddatafeeds": {
      "command": "uvx",
      "args": ["wooddatafeeds-mcp"],
      "env": {
        "WOODDATAFEEDS_PUBLIC_RECORDS_API_KEY": "your-key-from-aws-marketplace",
        "WOODDATAFEEDS_EMAIL_SECURITY_API_KEY": "your-key-from-aws-marketplace",
        "WOODDATAFEEDS_TECHSTACK_API_KEY": "your-key-from-aws-marketplace"
      }
    }
  }
}
```

> Optional overrides `WOODDATAFEEDS_TLS_SECURITY_API_KEY` and `WOODDATAFEEDS_GOVCON_API_KEY` (or a single shared `WOODDATAFEEDS_API_KEY` fallback) are also supported for higher production rate limits.

## Getting Your Free-Tier AWS Marketplace API Keys

1. Search for **Wood Data Feeds** on [AWS Marketplace](https://aws.amazon.com/marketplace/search/results?searchTerms=Wood+Data+Feeds).
2. Subscribe to the **API Key / Pay As You Go** listing(s) you need (50–100 free calls/month included; failed 4xx/5xx calls are never billed).
3. Click **Set up your account**, enter your email address, and copy your API key into the MCP environment variables above.

## Available MCP Tools (11 Tools)

| Tool | Description | Access / Metering |
|---|---|---|
| `check_tls_security_headers` | Grade TLS cert/protocol, HSTS, CSP, XFO, XCTO, Permissions-Policy, and `security.txt` (`0-100`) | 20/hr free preview (no key), or 100/mo free then `$0.01` |
| `lookup_federal_contracts` | Search live `USAspending.gov` federal contracts and grants by recipient (`limit` 1–25) | 20/hr free preview (no key), or 50/mo free then `$0.02` |
| `lookup_nonprofit_990` | Search IRS Form 990 nonprofits by name, state, or EIN with revenue/assets/liabilities | 20/hr free preview (no key), or 50/mo free then `$0.02` |
| `lookup_govcon_nonprofit_profile` | Unified `USAspending.gov` federal awards + IRS Form 990 nonprofit profile | 20/hr free preview (no key), or 50/mo free then `$0.02` |
| `lookup_sec_form_d` | Search live SEC EDGAR Form D private offerings (`limit` 1–10) | 50/mo free, then `$0.02` |
| `lookup_federal_lobbying` | Search federal Lobbying Disclosure Act filings (`lda.gov`) | 50/mo free, then `$0.02` |
| `lookup_clinical_trials` | Search ClinicalTrials.gov sponsored/collaborative studies (`limit` 1–25) | 50/mo free, then `$0.02` |
| `lookup_company_profile` | Unified SEC Form D + lobbying + clinical trials profile | 50/mo free, then `$0.05` |
| `check_email_domain_security` | Passive 0-100 email security audit (SPF/DKIM/DMARC/MTA-STS/DNSSEC) | 100/mo free, then `$0.01` |
| `lookup_website_tech_stack` | Detect 7,700+ web technologies with versions and confidence scores | 100/mo free, then `$0.01` |
| `check_wooddatafeeds_status` | Free `/health` check across all 5 APIs + key configuration status | Always free |

## Wood Data Feeds Cloud & AI Security Container Suite (AWS Marketplace)

Looking to deploy security and FinOps controls inside your own AWS VPC?
- [AegisLLM Guard](https://aegis.wooddatafeeds.com/) — VPC-local AI/LLM Guardrails, PII Scrubbing & Cost Budget Proxy (`$0.25/hr`)
- [CloudTrim FinOps](https://cloudtrim.wooddatafeeds.com/) — Read-Only AWS Idle Resource & Cost Optimizer (`$0.20/hr`)
- [SentinelIAM Audit](https://sentineliam.wooddatafeeds.com/) — Read-Only CIS AWS IAM & Security Posture Auditor (`$0.25/hr`)

- [AuditSnap](https://auditsnap.wooddatafeeds.com/) — Read-Only SOC 2 & HIPAA AWS Audit Evidence Packager (`$249/mo` or `$1,790/yr`)
- [RAGPrep](https://ragprep.wooddatafeeds.com/) — VPC-Local Document-to-Markdown & PII Scrubber for RAG (`$199/mo` or `$1,490/yr`)

## Glama MCP Directory

Explore tool schemas, inspect server metadata, or test interactively online via [MCP Inspector](https://glama.ai/mcp/inspector) on the [wooddatafeeds-mcp Glama MCP directory page](https://glama.ai/mcp/servers/@andrewwaunc/wooddatafeeds-mcp).

Support: `contact@wooddatafeeds.com`

<!-- mcp-name: io.github.andrewwaunc/wooddatafeeds-mcp -->
