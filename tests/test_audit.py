"""Journal structuré des commandes (lignes « CMD {json} ») lu par le moniteur."""

from __future__ import annotations

import json
import logging
import types

import pytest

from audit import command_options, log_command, log_event

from .conftest import FakeInteraction, invoke  # noqa: F401
from .test_prefix import prefix, send  # noqa: F401  (fixture réutilisée)


def records(caplog: pytest.LogCaptureFixture, kind: str = "CMD") -> list[dict]:
    out = []
    for r in caplog.records:
        if r.name == "botdiff.audit" and r.getMessage().startswith(kind + " "):
            out.append(json.loads(r.getMessage()[len(kind) + 1 :]))
    return out


def test_format(caplog, bot) -> None:
    caplog.set_level(logging.INFO, "botdiff.audit")
    it = FakeInteraction(bot, riot_id="Alice", tag="EUW")
    it.user.display_name = "Alice"
    it.guild.name = "Serveur test"
    member = types.SimpleNamespace(id=7, display_name="Bob")
    log_command(it, "goal set", source="slash", options={"membre": member, "rank": "GOLD"})
    (cmd,) = records(caplog)
    assert cmd["cmd"] == "goal set" and cmd["src"] == "slash" and cmd["status"] == "ok"
    assert cmd["user"] == "Alice" and cmd["guild"] == "Serveur test" and cmd["user_id"] == 42
    assert cmd["options"] == {"membre": "Bob (7)", "rank": "GOLD"}
    assert "error" not in cmd


def test_options_from_namespace(bot) -> None:
    it = FakeInteraction(bot, riot_id="x" * 300, tag=None)
    assert command_options(it) == {"riot_id": "x" * 100, "tag": None}


def test_event(caplog) -> None:
    caplog.set_level(logging.INFO, "botdiff.audit")
    log_event("match_alert", match_id="EUW1_1", players=["A#EUW"])
    assert records(caplog, "EVT") == [{"type": "match_alert", "match_id": "EUW1_1", "players": "['A#EUW']"}]


async def test_slash_errors_are_journaled(caplog, bot, cmds) -> None:
    caplog.set_level(logging.INFO, "botdiff.audit")
    await invoke(cmds, cmds.history, FakeInteraction(bot), "Inconnu", None)
    (cmd,) = records(caplog)
    assert cmd["cmd"] == "history" and cmd["src"] == "slash" and cmd["status"] == "user_error"
    assert cmd["error"]  # clé du message montré à l'utilisateur


async def test_prefix_success_and_error(caplog, prefix) -> None:  # noqa: F811
    caplog.set_level(logging.INFO, "botdiff.audit")
    await send(prefix, "$list")
    await send(prefix, "$history Nobody")
    ok, err = records(caplog)
    assert (ok["cmd"], ok["src"], ok["status"]) == ("list", "prefix", "ok") and ok["ms"] is not None
    assert (err["cmd"], err["src"], err["status"]) == ("history", "prefix", "user_error")


async def test_durees_separees_discord_et_bot(caplog, bot) -> None:
    import asyncio
    from datetime import UTC, datetime, timedelta

    from audit import mark_received

    caplog.set_level(logging.INFO, "botdiff.audit")
    it = FakeInteraction(bot)
    it.extras = {}
    it.created_at = datetime.now(UTC) - timedelta(milliseconds=300)  # clic 300 ms avant la réception
    mark_received(it)
    await asyncio.sleep(0.05)  # traitement
    log_command(it, "goal all", source="slash")
    (cmd,) = records(caplog)
    assert 250 <= cmd["discord_ms"] <= 400
    assert 50 <= cmd["bot_ms"] < 250
    assert cmd["ms"] >= cmd["discord_ms"] + cmd["bot_ms"] - 5


async def test_prefix_mesure_le_traitement_meme_en_erreur(caplog, prefix) -> None:  # noqa: F811
    caplog.set_level(logging.INFO, "botdiff.audit")
    await send(prefix, "$history Nobody")
    (err,) = records(caplog)
    assert err["status"] == "user_error" and err["bot_ms"] is not None and err["discord_ms"] is None


async def test_detail_par_etape_d_un_profil(caplog, tracked_bot, cmds) -> None:
    from audit import mark_received

    caplog.set_level(logging.INFO, "botdiff.audit")
    it = FakeInteraction(tracked_bot)
    it.extras = {}
    mark_received(it)
    await invoke(cmds, cmds.profile, it, "Alice", None)
    log_command(it, "profile", source="slash")
    (cmd,) = records(caplog)
    phases = cmd["phases"]
    assert "build_ms" in phases and "send_ms" in phases  # le faux client Riot ne passe pas par HTTP
    assert not any(k.startswith("_") for k in phases)  # compteurs internes non publiés


async def test_requetes_paralleles_comptees_une_fois() -> None:
    import asyncio

    from audit import _phases, waiting

    phases: dict = {}
    _phases.set(phases)

    async def call():
        with waiting("riot"):
            await asyncio.sleep(0.05)

    await asyncio.gather(*(call() for _ in range(5)))
    assert phases["riot_calls"] == 5
    assert 40 <= phases["riot_ms"] < 150  # durée réelle, pas 5 × 50 ms
