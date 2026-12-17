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
        res = await mcp.call_tool("lookup_sec_form_d", {"company": "Moderna", "limit": 3})
        assert res is not None
    finally:
        await mock_client.close()
        set_client(None)
