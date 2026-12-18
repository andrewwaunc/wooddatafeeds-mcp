"""Tests for FastMCP tool registration and execution."""

import httpx
import pytest

from wooddatafeeds_mcp.client import ApiConfig, WoodDataFeedsClient
from wooddatafeeds_mcp.server import mcp, set_client


@pytest.mark.asyncio
async def test_all_tools_registered_and_callable():
    tools = await mcp.list_tools()
    names = {t.name for t in tools}
    assert names == {
        "lookup_sec_form_d",
        "lookup_federal_lobbying",
        "lookup_clinical_trials",
        "lookup_company_profile",
        "check_email_domain_security",
        "lookup_website_tech_stack",
        "check_tls_security_headers",
        "lookup_federal_contracts",
        "lookup_nonprofit_990",
        "lookup_govcon_nonprofit_profile",
        "check_wooddatafeeds_status",
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"mocked_path": request.url.path})

    mock_client = WoodDataFeedsClient(
        config=ApiConfig(
            public_records_api_key="k1",
            email_security_api_key="k2",
            techstack_api_key="k3",
        ),
        transport=httpx.MockTransport(handler),
    )
    set_client(mock_client)
    try:
        res1 = await mcp.call_tool("lookup_sec_form_d", {"company": "Moderna", "limit": 3})
        assert res1 is not None
        res2 = await mcp.call_tool("check_tls_security_headers", {"domain": "example.com"})
        assert res2 is not None
        res3 = await mcp.call_tool("lookup_federal_contracts", {"recipient": "Palantir"})
        assert res3 is not None
        res4 = await mcp.call_tool("lookup_nonprofit_990", {"query": "Red Cross"})
        assert res4 is not None
        res5 = await mcp.call_tool("lookup_govcon_nonprofit_profile", {"name": "Moderna"})
        assert res5 is not None
    finally:
        await mock_client.close()
        set_client(None)
