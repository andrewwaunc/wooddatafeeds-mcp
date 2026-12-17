# Publishing Guide: wooddatafeeds-mcp

## 1. Build & Publish to PyPI

```powershell
cd wooddatafeeds-mcp
uv build
uv publish --token <YOUR_PYPI_API_TOKEN>
```

Once published, anyone can run the server instantly with zero local clone via:

```bash
uvx wooddatafeeds-mcp
```

## 2. Push to GitHub & Submit to MCP Directories

1. Create a public GitHub repository (e.g., `github.com/wooddatafeeds/wooddatafeeds-mcp`) and push this directory.
2. Add GitHub topics: `mcp`, `mcp-server`, `model-context-protocol`, `aws-marketplace`, `sec-edgar`, `dmarc`, `wappalyzer`, `ai-agents`.
3. Submit the GitHub repo to:
   - **Smithery** (`smithery.ai` — uses `smithery.yaml` included in repo root)
   - **Glama** (`glama.ai/mcp/servers`)
   - **Official MCP Registry** (uses `server.json` included in repo root)
   - **`awesome-mcp-servers`** (open a PR linking to the repo)

## 3. Ready-to-Post Launch Blurb

**Title:** `Show HN / Dev.to: wooddatafeeds-mcp - Give AI agents live SEC Form D, lobbying, clinical trials, DMARC grades, and Wappalyzer lookups via AWS Marketplace`

We packaged our 3 live AWS Marketplace intelligence APIs into a single open-source MCP server (`uvx wooddatafeeds-mcp`):
- `lookup_sec_form_d`, `lookup_federal_lobbying`, `lookup_clinical_trials`, `lookup_company_profile` (50 free lookups/mo)
- `check_email_domain_security` — passive 0-100 SPF/DKIM/DMARC/MTA-STS/DNSSEC grader (100 free checks/mo)
- `lookup_website_tech_stack` — 7,700+ web technologies with versions & confidence (100 free lookups/mo)

Failed 4xx/5xx queries are never billed, and if you already have an AWS account, spend flows right onto your existing AWS bill with zero separate SaaS contracts.
