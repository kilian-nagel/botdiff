"""Fixtures et faux objets partagés par les tests.

Aucun test ne touche au réseau : l'API Riot, Discord et Data Dragon sont simulés.
"""

from __future__ import annotations

import copy
import os
import sys
import tempfile
import types
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

# Le code importe database.py à l'import de bot.py : on pointe vers un dossier temporaire.
os.environ.setdefault("BOTDIFF_DATA_DIR", tempfile.mkdtemp(prefix="botdiff-tests-"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import bot as botmod  # noqa: E402
from database import Database  # noqa: E402
from riot_api import RiotAPIError  # noqa: E402

PA, PB = "puuid-A", "puuid-B"
GUILD_ID, CHANNEL_ID = 1, 10


# ── Données de match ────────────────────────────────────────
def make_participant(
    puuid: str,
    team: int,
    win: bool,
    champ: str = "Ahri",
    kills: int = 5,
    deaths: int = 2,
    assists: int = 7,
    damage: int = 20000,
) -> dict[str, Any]:
    return {
        "puuid": puuid,
        "teamId": team,
        "win": win,
        "championName": champ,
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "totalDamageDealtToChampions": damage,
        "totalMinionsKilled": 150,
        "neutralMinionsKilled": 10,
        "visionScore": 20,
        "summoner1Id": 4,
        "summoner2Id": 14,
        "riotIdGameName": puuid,
        "item0": 3089,
        "item1": 3020,
        "item6": 3340,
    }


def make_match(
    match_id: str, participants: list[dict[str, Any]], duration: int = 1800, queue: int = 420
) -> dict[str, Any]:
    return {
        "metadata": {"matchId": match_id},
        "info": {"gameDuration": duration, "queueId": queue, "participants": participants},
    }


MATCHES: dict[str, dict[str, Any]] = {
    "EUW1_100": make_match(
        "EUW1_100", [make_participant(PA, 100, True), make_participant(PB, 200, False, "Zed")]
    ),
    # Premade A + B (même équipe), victoire.
    "EUW1_200": make_match(
        "EUW1_200",
        [
            make_participant(PA, 100, True),
            make_participant(PB, 100, True, "Lux"),
            make_participant("other", 200, False, "Garen", damage=9000),
        ],
    ),
    # Remake (< 4 min).
    "EUW1_250": make_match("EUW1_250", [make_participant(PB, 100, False, "Lux")], duration=200),
    "EUW1_300": make_match("EUW1_300", [make_participant(PB, 100, False, "Lux")]),
    "EUW1_301": make_match("EUW1_301", [make_participant(PB, 100, False, "Lux")]),
}


# ── Faux client Riot ────────────────────────────────────────
class FakeRiot:
    def __init__(self) -> None:
        self.match_ids: dict[str, list[str]] = {PA: ["EUW1_100"], PB: ["EUW1_100"]}
        self.ranks: dict[str, tuple[str, str]] = {PA: ("GOLD", "I"), PB: ("SILVER", "II")}
        self.fail_match_ids: dict[str, Exception] = {}
        self.accounts = {PA: ("Alice", "EUW"), PB: ("Bob", "EUW")}

    async def get_match_ids(self, puuid: str, count: int = 5, start: int = 0, queue: int | None = None):
        if puuid in self.fail_match_ids:
            raise self.fail_match_ids[puuid]
        return list(self.match_ids.get(puuid, []))[:count]

    async def get_match_detail(self, match_id: str):
        if match_id not in MATCHES:
            raise RiotAPIError(404, "match not found")
        return copy.deepcopy(MATCHES[match_id])

    async def get_league_entries_by_puuid(self, platform: str, puuid: str):
        tier, rank = self.ranks[puuid]
        return [
            {
                "queueType": "RANKED_SOLO_5x5",
                "tier": tier,
                "rank": rank,
                "leaguePoints": 50,
                "wins": 10,
                "losses": 8,
            }
        ]

    async def get_puuid(self, game_name: str, tag_line: str) -> str:
        for puuid, (name, _tag) in self.accounts.items():
            if name.lower() == game_name.lower():
                return puuid
        raise RiotAPIError(404, "Data not found")

    async def get_account_by_puuid(self, puuid: str):
        name, tag = self.accounts[puuid]
        return {"puuid": puuid, "gameName": name, "tagLine": tag}

    async def get_summoner_by_puuid(self, platform: str, puuid: str):
        return {"summonerLevel": 321, "profileIconId": 1}

    async def close(self) -> None:
        pass


# ── Faux objets Discord ─────────────────────────────────────
class Recorder:
    """Enregistre les envois (channel.send / followup.send / response.send_message)."""

    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []

    async def _record(self, content: str | None = None, **kwargs: Any) -> None:
        kwargs["content"] = content
        self.sent.append(kwargs)


class FakeChannel(Recorder):
    id = CHANNEL_ID

    async def send(self, content: str | None = None, **kwargs: Any) -> None:
        await self._record(content, **kwargs)


class FakeInteraction:
    def __init__(self, client: Any, guild_id: int | None = GUILD_ID) -> None:
        self.client = client
        self.guild = types.SimpleNamespace(id=guild_id) if guild_id is not None else None
        self.guild_id = guild_id
        self.channel_id = CHANNEL_ID
        self.user = types.SimpleNamespace(mention="<@42>")
        self.deferred = False
        rec = Recorder()
        self.sent = rec.sent

        it = self

        class _Response:
            async def defer(self, thinking: bool = False, **_: Any) -> None:
                it.deferred = True

            async def send_message(self, content: str | None = None, **kwargs: Any) -> None:
                await rec._record(content, **kwargs)

        class _Followup:
            async def send(self, content: str | None = None, **kwargs: Any) -> None:
                await rec._record(content, **kwargs)

        self.response = _Response()
        self.followup = _Followup()


def embeds_of(message: dict[str, Any]) -> list[Any]:
    if message.get("embeds"):
        return list(message["embeds"])
    if message.get("embed") is not None:
        return [message["embed"]]
    return []


def files_of(message: dict[str, Any]) -> list[str]:
    files = message.get("files") or ([message["file"]] if message.get("file") else [])
    return [f.filename for f in files]


def button_labels(view: Any) -> list[str]:
    labels = []
    for child in view.children:
        item = getattr(child, "item", child)  # DynamicItem enveloppe un Button
        labels.append(item.label)
    return labels


# ── Fixtures ────────────────────────────────────────────────
@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remplace les téléchargements Data Dragon par des images/versions factices."""

    async def fake_download(session: Any, url: str) -> Image.Image:
        return Image.new("RGBA", (64, 64), (200, 50, 50, 255))

    async def fake_version(session: Any) -> str:
        return "99.1.1"

    for modname in ("embeds.images", "embeds.profile", "embeds.match", "embeds.history", "embeds.utils"):
        mod = sys.modules.get(modname)
        if mod is None:
            continue
        if hasattr(mod, "_download_image"):
            monkeypatch.setattr(mod, "_download_image", fake_download)
        if hasattr(mod, "_get_latest_version"):
            monkeypatch.setattr(mod, "_get_latest_version", fake_version)


@pytest.fixture
def db(tmp_path: Path) -> Database:
    database = Database(tmp_path / "test.db")
    yield database
    database.close()


@pytest.fixture
def riot() -> FakeRiot:
    return FakeRiot()


@pytest.fixture
def channel() -> FakeChannel:
    return FakeChannel()


@pytest.fixture
def bot(riot: FakeRiot, db: Database, channel: FakeChannel) -> botmod.BotDiff:
    b = botmod.BotDiff(riot_api=riot, db=db, platform="euw1")
    b.get_channel = lambda cid: channel if cid == CHANNEL_ID else None  # type: ignore[method-assign]
    return b


@pytest.fixture
def tracked_bot(bot: botmod.BotDiff, db: Database) -> botmod.BotDiff:
    """Bot avec Alice et Bob suivis et le salon d'alerte configuré."""
    db.add_player("Alice", "EUW", PA, GUILD_ID)
    db.add_player("Bob", "EUW", PB, GUILD_ID)
    db.set_channel(GUILD_ID, CHANNEL_ID)
    return bot


async def run_cycle(b: botmod.BotDiff) -> None:
    """Exécute un seul passage de la boucle de tracking."""
    await b.check_matches_loop.coro(b)
