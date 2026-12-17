"""Unit tests for WoodDataFeedsClient using httpx.MockTransport."""

import json

import httpx
import pytest

from wooddatafeeds_mcp.client import ApiConfig, WoodDataFeedsClient


def _make_client(handler, **overrides) -> WoodDataFeedsClient:
    cfg = ApiConfig(
        public_records_api_key=overrides.get("public_records_api_key", "key-pub"),
        email_security_api_key=overrides.get("email_security_api_key", "key-email"),
        techstack_api_key=overrides.get("techstack_api_key", "key-tech"),
    )
    return WoodDataFeedsClient(config=cfg, transport=httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_public_records_endpoints_and_limit_clamping():
    seen: list[tuple[str, str, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.url.path, request.url.query.decode("utf-8"), request.headers.get("x-api-key")))
        return httpx.Response(200, json={"ok": True, "path": request.url.path})

    client = _make_client(handler)
    try:
        r1 = await client.lookup_sec_form_d("Moderna", limit=99)
        assert r1["ok"] is True
        r2 = await client.lookup_federal_lobbying("Moderna", year=2026)
        assert r2["ok"] is True
        r3 = await client.lookup_clinical_trials("Moderna", status="RECRUITING", limit=50)
        assert r3["ok"] is True
        r4 = await client.lookup_company_profile("Moderna")
        assert r4["ok"] is True

        assert seen[0][0] == "/v1/form-d"
        assert "limit=10" in seen[0][1]
        assert seen[0][2] == "key-pub"
        assert seen[1][0] == "/v1/lobbying"
        assert "year=2026" in seen[1][1]
        assert seen[2][0] == "/v1/clinical-trials"
        assert "limit=25" in seen[2][1]
        assert "status=RECRUITING" in seen[2][1]
        assert seen[3][0] == "/v1/company-profile"
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_email_security_and_techstack_endpoints():
    seen: list[tuple[str, str, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.url.path, request.url.query.decode("utf-8"), request.headers.get("x-api-key")))
        return httpx.Response(200, json={"score": 95})

    client = _make_client(handler)
    try:
        e_res = await client.check_email_domain_security("example.com", dkim_selectors="s1,s2")
        assert e_res["score"] == 95
        t_res = await client.lookup_website_tech_stack("wordpress.org")
        assert t_res["score"] == 95

        assert seen[0] == ("/v1/check", "domain=example.com&dkim_selectors=s1%2Cs2", "key-email")
        assert seen[1] == ("/v1/lookup", "url=wordpress.org", "key-tech")
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_missing_api_key_returns_onboarding_payload():
    def handler(_request: httpx.Request) -> httpx.Response:
        raise AssertionError("HTTP call should not happen when key is missing")

    client = _make_client(handler, public_records_api_key="")
    try:
        res = await client.lookup_sec_form_d("Moderna")
        assert res["error"] == "missing_api_key"
        assert res["env_var"] == "WOODDATAFEEDS_PUBLIC_RECORDS_API_KEY"
        assert "aws.amazon.com/marketplace" in res["subscribe_url"]
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_error_handling_and_health_check():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/health":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/v1/check":
            return httpx.Response(429, text="rate limit")
        return httpx.Response(401, text="invalid key")

    client = _make_client(handler)
    try:
        rate_res = await client.check_email_domain_security("example.com")
        assert rate_res["error"] == "rate_limited"
        assert rate_res["status_code"] == 429

        unauth_res = await client.lookup_website_tech_stack("example.com")
        assert unauth_res["error"] == "unauthorized"
        assert unauth_res["status_code"] == 401

        status_res = await client.check_wooddatafeeds_status()
        assert status_res["provider"] == "Wood Data Feeds"
        assert set(status_res["services"].keys()) == {"public_records", "email_security", "techstack"}
        assert status_res["services"]["public_records"]["health"]["status"] == "ok"
    finally:
        await client.close()
