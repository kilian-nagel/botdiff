"""Tests du client Riot contre un vrai serveur HTTP local (aiohttp)."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp
import pytest
from aiohttp import web

import riot_api
from riot_api import RiotAPI, RiotAPIError


@pytest.fixture
async def server() -> Any:
    state: dict[str, Any] = {"rl_hits": 0, "paths": []}

    async def handler(request: web.Request) -> web.StreamResponse:
        path = request.raw_path.split("?")[0]
        state["paths"].append(path)
        state["token"] = request.headers.get("X-Riot-Token")
        state["query"] = dict(request.query)
        if "/accounts/by-riot-id/" in path:
            return web.json_response({"puuid": "PUUID-123"})
        if "/accounts/by-puuid/" in path:
            return web.json_response({"gameName": "Alice", "tagLine": "EUW"})
        if path == "/ok":
            return web.json_response({"ok": True})
        if path == "/rate-limited-twice":
            state["rl_hits"] += 1
            if state["rl_hits"] <= 2:
                return web.Response(status=429, headers={"Retry-After": "0"})
            return web.json_response({"hits": state["rl_hits"]})
        if path == "/rate-limited-forever":
            return web.Response(status=429, headers={"Retry-After": "0"})
        if path == "/not-found":
            return web.Response(status=404, text="Data not found")
        if path == "/slow":
            await asyncio.sleep(2)
            return web.json_response({})
        return web.Response(status=500, text="boom")

    app = web.Application()
    app.router.add_route("GET", "/{tail:.*}", handler)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]  # type: ignore[union-attr]
    state["base"] = f"http://127.0.0.1:{port}"
    yield state
    await runner.cleanup()


@pytest.fixture
async def client(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.setattr(RiotAPI, "TIMEOUT", aiohttp.ClientTimeout(total=0.5))
    c = RiotAPI("KEY", region="europe")
    yield c
    await c.close()


async def test_succes_avec_token_et_params(server, client) -> None:
    data = await client._request(server["base"] + "/ok", params={"count": 5})
    assert data == {"ok": True}
    assert server["token"] == "KEY"
    assert server["query"] == {"count": "5"}


async def test_429_puis_succes(server, client) -> None:
    data = await client._request(server["base"] + "/rate-limited-twice")
    assert data == {"hits": 3}


async def test_429_permanent(server, client) -> None:
    with pytest.raises(RiotAPIError) as exc:
        await client._request(server["base"] + "/rate-limited-forever")
    assert exc.value.status == 429


@pytest.mark.parametrize("path, status", [("/not-found", 404), ("/server-error", 500)])
async def test_erreurs_http(server, client, path, status) -> None:
    with pytest.raises(RiotAPIError) as exc:
        await client._request(server["base"] + path)
    assert exc.value.status == status


async def test_timeout_converti_en_riot_api_error(server, client) -> None:
    with pytest.raises(RiotAPIError) as exc:
        await client._request(server["base"] + "/slow")
    assert exc.value.status == 0


async def test_serveur_injoignable_converti_en_riot_api_error(client) -> None:
    with pytest.raises(RiotAPIError) as exc:
        await client._request("http://127.0.0.1:1/x")
    assert exc.value.status == 0


async def test_get_puuid_encode_le_riot_id(server, client, monkeypatch) -> None:
    monkeypatch.setattr(
        riot_api,
        "ACCOUNT_V1_URL",
        server["base"] + "/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}",
    )
    assert await client.get_puuid("Héro/Test ?", "EU W") == "PUUID-123"
    assert server["paths"][-1] == (
        "/riot/account/v1/accounts/by-riot-id/H%C3%A9ro%2FTest%20%3F/EU%20W"
    )


async def test_get_account_by_puuid(server, client, monkeypatch) -> None:
    monkeypatch.setattr(
        riot_api,
        "ACCOUNT_V1_PUUID_URL",
        server["base"] + "/riot/account/v1/accounts/by-puuid/{puuid}",
    )
    assert await client.get_account_by_puuid("P") == {"gameName": "Alice", "tagLine": "EUW"}
