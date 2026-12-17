"""FastMCP server exposing Wood Data Feeds AWS Marketplace APIs."""

from __future__ import annotations

import argparse
from contextlib import asynccontextmanager
import sys
from typing import Any

from mcp.server.fastmcp import FastMCP

from wooddatafeeds_mcp.client import WoodDataFeedsClient


_client: WoodDataFeedsClient | None = None


def get_client() -> WoodDataFeedsClient:
    """Return the active WoodDataFeedsClient, creating one lazily if needed."""
    global _client
    if _client is None:
        _client = WoodDataFeedsClient()
    return _client


def set_client(client: WoodDataFeedsClient | None) -> None:
    """Override the active client (primarily for testing)."""
    global _client
    _client = client


@asynccontextmanager
async def _lifespan(_server: FastMCP):
    client = get_client()
    try:
        yield
    finally:
        await client.close()
        set_client(None)


mcp = FastMCP("wooddatafeeds-mcp", lifespan=_lifespan)


@mcp.tool()
async def lookup_sec_form_d(company: str, limit: int = 5) -> dict[str, Any]:
    """Look up live SEC EDGAR Form D private fundraising filings for a company.

    Use this when researching whether a private US company has raised capital
    under Regulation D, including filing dates, offering sizes, and amounts sold.
    Args:
        company: Company name to search (e.g., "Anthropic" or "Moderna").
        limit: Maximum filings to return (1 to 10, default 5).
    """
    return await get_client().lookup_sec_form_d(company=company, limit=limit)


@mcp.tool()
async def lookup_federal_lobbying(
    company: str,
    year: int | None = None,
) -> dict[str, Any]:
    """Look up live federal Lobbying Disclosure Act (lda.gov) filings naming a company as client.

    Use this to inspect corporate federal policy engagement, lobbying issues, and spend.
    Args:
        company: Company name to search.
        year: Optional filing year (e.g., 2026). Defaults to current and prior year.
    """
    return await get_client().lookup_federal_lobbying(company=company, year=year)


@mcp.tool()
async def lookup_clinical_trials(
    company: str,
    status: str | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Look up live ClinicalTrials.gov studies sponsored or collaborated on by a company.

    Use this to inspect biotech and pharma R&D pipelines, trial phases, and enrollment.
    Args:
        company: Sponsor or collaborator company name (e.g., "Moderna").
        status: Optional recruitment status filter (e.g., "RECRUITING", "COMPLETED").
        limit: Maximum trials to return (1 to 25, default 10).
    """
    return await get_client().lookup_clinical_trials(
        company=company,
        status=status,
        limit=limit,
    )


@mcp.tool()
async def lookup_company_profile(company: str) -> dict[str, Any]:
    """Retrieve a combined company profile uniting SEC Form D, federal lobbying, and clinical trials.

    Use this for comprehensive investment due diligence, sales intelligence, or compliance checks
    in a single call.
    Args:
        company: Company name to look up.
    """
    return await get_client().lookup_company_profile(company=company)


@mcp.tool()
async def check_email_domain_security(
    domain: str,
    dkim_selectors: str | None = None,
) -> dict[str, Any]:
    """Grade a domain's email security 0-100 (A-F) across SPF, DKIM, DMARC, MX, MTA-STS, TLS-RPT, BIMI, and DNSSEC.

    Performs passive DNS and MTA-STS policy inspection (no probe emails sent) and returns
    prioritized remediation steps.
    Args:
        domain: Domain or email address to check (e.g., "example.com").
        dkim_selectors: Optional comma-separated custom DKIM selectors (up to 10).
    """
    return await get_client().check_email_domain_security(
        domain=domain,
        dkim_selectors=dkim_selectors,
    )


@mcp.tool()
async def lookup_website_tech_stack(url: str) -> dict[str, Any]:
    """Detect 7,700+ web technologies on a website (CMS, ecommerce, analytics, JS frameworks, CDN, hosting, email).

    Reads one public page (respecting robots.txt) plus public DNS records without executing JS.
    Args:
        url: Website URL or domain name (e.g., "wordpress.org").
    """
    return await get_client().lookup_website_tech_stack(url=url)


@mcp.tool()
async def check_wooddatafeeds_status() -> dict[str, Any]:
    """Check free /health endpoints, API key status, and AWS Marketplace subscription info for Wood Data Feeds APIs.

    Does not require an API key and never incurs charges.
    """
    return await get_client().check_wooddatafeeds_status()


def main() -> int:
    """CLI entrypoint for wooddatafeeds-mcp."""
    parser = argparse.ArgumentParser(
        description="Wood Data Feeds MCP Server for AWS Marketplace APIs"
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="MCP transport protocol (default: stdio)",
    )
    args = parser.parse_args()
    mcp.run(transport=args.transport)
    return 0


if __name__ == "__main__":
    sys.exit(main())
