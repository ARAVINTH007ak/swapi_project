import pytest
import httpx
from unittest.mock import AsyncMock, MagicMock, patch
from swapi.ingestion.client import fetch_resource, fetch_all


@pytest.mark.asyncio
async def test_fetch_resource_flat_list():
    mock_client = AsyncMock()
    mock_client.get.return_value = MagicMock(
        json=lambda: [{"name": "Luke", "url": "https://swapi.info/api/people/1/"}],
        raise_for_status=MagicMock(),
    )
    results = await fetch_resource(mock_client, "https://swapi.info/api", "people")
    assert len(results) == 1
    assert results[0]["name"] == "Luke"


@pytest.mark.asyncio
async def test_fetch_resource_paginated():
    responses = [
        MagicMock(json=lambda: {"results": [{"name": "Luke"}], "next": "https://swapi.info/api/people/?page=2"}, raise_for_status=MagicMock()),
        MagicMock(json=lambda: {"results": [{"name": "Leia"}], "next": None}, raise_for_status=MagicMock()),
    ]
    mock_client = AsyncMock()
    mock_client.get.side_effect = responses
    results = await fetch_resource(mock_client, "https://swapi.info/api", "people")
    assert len(results) == 2
