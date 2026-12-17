"""Async HTTP client for Wood Data Feeds AWS Marketplace APIs."""

from __future__ import annotations

from dataclasses import dataclass
import os
from typing import Any

import httpx


MARKETPLACE_SEARCH_URL = (
    "https://aws.amazon.com/marketplace/search/results?searchTerms=Wood+Data+Feeds"
)
DEFAULT_PUBLIC_RECORDS_URL = (
    "https://6zgcci5enjh7nocrkbdosk5ncm0ihrcs.lambda-url.us-east-1.on.aws"
)
DEFAULT_EMAIL_SECURITY_URL = (
    "https://pvdktg6mh7zpr3i2aa2ihibrma0cpugf.lambda-url.us-east-1.on.aws"
)
DEFAULT_TECHSTACK_URL = (
    "https://ofi7wui64xkvjdht7knq3xfomu0tlncu.lambda-url.us-east-1.on.aws"
)


@dataclass(frozen=True)
class ServiceSpec:
    """Metadata for an individual Wood Data Feeds API service."""

    key: str
    name: str
    env_var: str
    free_tier: str
    pricing: str
    marketplace_url: str


SERVICES: dict[str, ServiceSpec] = {
    "public_records": ServiceSpec(
        key="public_records",
        name="Company Public Records API (Form D, Lobbying, Clinical Trials)",
        env_var="WOODDATAFEEDS_PUBLIC_RECORDS_API_KEY",
        free_tier="First 50 lookups per month free",
        pricing="$0.02 per single-source lookup, $0.05 per full company profile",
        marketplace_url="https://aws.amazon.com/marketplace/search/results?searchTerms=Company+Public+Records+API",
    ),
    "email_security": ServiceSpec(
        key="email_security",
        name="Email Domain Security Check API (SPF, DKIM, DMARC Grader)",
        env_var="WOODDATAFEEDS_EMAIL_SECURITY_API_KEY",
        free_tier="First 100 checks per month free",
        pricing="$0.01 per successful check",
        marketplace_url="https://aws.amazon.com/marketplace/search/results?searchTerms=Email+Domain+Security+Check+API",
    ),
    "techstack": ServiceSpec(
        key="techstack",
        name="Website Tech Stack Lookup API (Pay As You Go)",
        env_var="WOODDATAFEEDS_TECHSTACK_API_KEY",
        free_tier="First 100 lookups per month free",
        pricing="$0.01 per successful lookup",
        marketplace_url="https://aws.amazon.com/marketplace/search/results?searchTerms=Website+Tech+Stack+Lookup+API",
    ),
}


@dataclass(frozen=True)
class ApiConfig:
    """Configuration for endpoints, API keys, and HTTP timeouts."""

    public_records_base_url: str = DEFAULT_PUBLIC_RECORDS_URL
    email_security_base_url: str = DEFAULT_EMAIL_SECURITY_URL
    techstack_base_url: str = DEFAULT_TECHSTACK_URL
    public_records_api_key: str = ""
    email_security_api_key: str = ""
    techstack_api_key: str = ""
    timeout_seconds: float = 30.0

    @classmethod
    def from_env(cls) -> ApiConfig:
        """Load configuration from environment variables."""
        shared = os.environ.get("WOODDATAFEEDS_API_KEY", "").strip()
        return cls(
            public_records_base_url=os.environ.get(
                "WOODDATAFEEDS_PUBLIC_RECORDS_URL", DEFAULT_PUBLIC_RECORDS_URL
            ).rstrip("/"),
            email_security_base_url=os.environ.get(
                "WOODDATAFEEDS_EMAIL_SECURITY_URL", DEFAULT_EMAIL_SECURITY_URL
            ).rstrip("/"),
            techstack_base_url=os.environ.get(
                "WOODDATAFEEDS_TECHSTACK_URL", DEFAULT_TECHSTACK_URL
            ).rstrip("/"),
            public_records_api_key=(
                os.environ.get("WOODDATAFEEDS_PUBLIC_RECORDS_API_KEY", "").strip() or shared
            ),
            email_security_api_key=(
                os.environ.get("WOODDATAFEEDS_EMAIL_SECURITY_API_KEY", "").strip() or shared
            ),
            techstack_api_key=(
                os.environ.get("WOODDATAFEEDS_TECHSTACK_API_KEY", "").strip() or shared
            ),
            timeout_seconds=float(os.environ.get("WOODDATAFEEDS_TIMEOUT", "30.0")),
        )


class WoodDataFeedsClient:
    """Reusable async client for Wood Data Feeds AWS Marketplace APIs."""

    def __init__(
        self,
        config: ApiConfig | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._cfg = config or ApiConfig.from_env()
        self._http = httpx.AsyncClient(
            timeout=self._cfg.timeout_seconds,
            transport=transport,
        )

    async def close(self) -> None:
        """Close the underlying HTTP client."""
        await self._http.aclose()

    def _base_url(self, service_key: str) -> str:
        if service_key == "public_records":
            return self._cfg.public_records_base_url
        if service_key == "email_security":
            return self._cfg.email_security_base_url
        return self._cfg.techstack_base_url

    def _api_key(self, service_key: str) -> str:
        if service_key == "public_records":
            return self._cfg.public_records_api_key
        if service_key == "email_security":
            return self._cfg.email_security_api_key
        return self._cfg.techstack_api_key

    def _missing_key_payload(self, service_key: str) -> dict[str, Any]:
        spec = SERVICES[service_key]
        return {
            "error": "missing_api_key",
            "service": spec.name,
            "env_var": spec.env_var,
            "fallback_env_var": "WOODDATAFEEDS_API_KEY",
            "free_tier": spec.free_tier,
            "pricing": spec.pricing,
            "subscribe_url": MARKETPLACE_SEARCH_URL,
            "instructions": (
                f"Subscribe to '{spec.name}' on AWS Marketplace ({spec.free_tier}), "
                f"click 'Set up your account' to generate your API key, and set "
                f"{spec.env_var} (or WOODDATAFEEDS_API_KEY)."
            ),
        }

    async def _get_json(
        self,
        service_key: str,
        path: str,
        params: dict[str, Any] | None = None,
        require_key: bool = True,
    ) -> dict[str, Any]:
        api_key = self._api_key(service_key)
        if require_key and not api_key:
            return self._missing_key_payload(service_key)

        url = f"{self._base_url(service_key)}{path}"
        headers: dict[str, str] = {}
        if api_key:
            headers["x-api-key"] = api_key

        try:
            resp = await self._http.get(url, params=params, headers=headers)
        except httpx.HTTPError as exc:
            return {
                "error": "network_error",
                "service": SERVICES[service_key].name,
                "detail": str(exc),
                "note": "Failed requests are never billed.",
            }

        if resp.status_code == 401:
            return {
                "error": "unauthorized",
                "status_code": 401,
                "service": SERVICES[service_key].name,
                "detail": "API key was rejected or revoked.",
                "subscribe_url": MARKETPLACE_SEARCH_URL,
                "note": "Failed requests (4xx/5xx) are never billed.",
            }
        if resp.status_code == 402:
            return {
                "error": "payment_required",
                "status_code": 402,
                "service": SERVICES[service_key].name,
                "detail": "This endpoint requires an active subscription or x402 payment header.",
                "subscribe_url": MARKETPLACE_SEARCH_URL,
            }
        if resp.status_code == 429:
            return {
                "error": "rate_limited",
                "status_code": 429,
                "service": SERVICES[service_key].name,
                "detail": "Rate limit exceeded (default 600/min, 10,000/day). Email contact@wooddatafeeds.com to raise limits.",
                "note": "Failed requests (4xx/5xx) are never billed.",
            }
        if resp.status_code >= 400:
            return {
                "error": "api_error",
                "status_code": resp.status_code,
                "service": SERVICES[service_key].name,
                "detail": resp.text,
                "note": "Failed requests (4xx/5xx) are never billed.",
            }

        return resp.json()

    async def lookup_sec_form_d(self, company: str, limit: int = 5) -> dict[str, Any]:
        """Look up SEC Form D private securities offerings for a company."""
        cleaned = company.strip()
        if not cleaned:
            return {"error": "invalid_parameter", "detail": "'company' must not be empty."}
        bounded = max(1, min(int(limit), 10))
        return await self._get_json(
            "public_records",
            "/v1/form-d",
            params={"company": cleaned, "limit": bounded},
        )

    async def lookup_federal_lobbying(
        self,
        company: str,
        year: int | None = None,
    ) -> dict[str, Any]:
        """Look up federal Lobbying Disclosure Act (lda.gov) filings for a company."""
        cleaned = company.strip()
        if not cleaned:
            return {"error": "invalid_parameter", "detail": "'company' must not be empty."}
        params: dict[str, Any] = {"company": cleaned}
        if year is not None:
            params["year"] = int(year)
        return await self._get_json("public_records", "/v1/lobbying", params=params)

    async def lookup_clinical_trials(
        self,
        company: str,
        status: str | None = None,
        limit: int = 10,
    ) -> dict[str, Any]:
        """Look up ClinicalTrials.gov studies sponsored or collaborated on by a company."""
        cleaned = company.strip()
        if not cleaned:
            return {"error": "invalid_parameter", "detail": "'company' must not be empty."}
        bounded = max(1, min(int(limit), 25))
        params: dict[str, Any] = {"company": cleaned, "limit": bounded}
        if status and status.strip():
            params["status"] = status.strip()
        return await self._get_json("public_records", "/v1/clinical-trials", params=params)

    async def lookup_company_profile(self, company: str) -> dict[str, Any]:
        """Look up combined SEC Form D, federal lobbying, and clinical trials for a company."""
        cleaned = company.strip()
        if not cleaned:
            return {"error": "invalid_parameter", "detail": "'company' must not be empty."}
        return await self._get_json(
            "public_records",
            "/v1/company-profile",
            params={"company": cleaned},
        )

    async def check_email_domain_security(
        self,
        domain: str,
        dkim_selectors: str | None = None,
    ) -> dict[str, Any]:
        """Grade a domain's email security (SPF, DKIM, DMARC, MX, MTA-STS, TLS-RPT, BIMI, DNSSEC)."""
        cleaned = domain.strip()
        if not cleaned:
            return {"error": "invalid_parameter", "detail": "'domain' must not be empty."}
        params: dict[str, Any] = {"domain": cleaned}
        if dkim_selectors and dkim_selectors.strip():
            params["dkim_selectors"] = dkim_selectors.strip()
        return await self._get_json("email_security", "/v1/check", params=params)

    async def lookup_website_tech_stack(self, url: str) -> dict[str, Any]:
        """Detect 7,700+ web technologies on a website URL or domain."""
        cleaned = url.strip()
        if not cleaned:
            return {"error": "invalid_parameter", "detail": "'url' must not be empty."}
        return await self._get_json(
            "techstack",
            "/v1/lookup",
            params={"url": cleaned},
        )

    async def check_wooddatafeeds_status(self) -> dict[str, Any]:
        """Check live /health endpoints and API key configuration for all Wood Data Feeds APIs."""
        services_status: dict[str, Any] = {}
        for key, spec in SERVICES.items():
            health = await self._get_json(key, "/health", require_key=False)
            services_status[key] = {
                "name": spec.name,
                "api_key_configured": bool(self._api_key(key)),
                "env_var": spec.env_var,
                "free_tier": spec.free_tier,
                "pricing": spec.pricing,
                "health": health,
            }
        return {
            "provider": "Wood Data Feeds",
            "subscribe_url": MARKETPLACE_SEARCH_URL,
            "support_email": "contact@wooddatafeeds.com",
            "services": services_status,
        }
