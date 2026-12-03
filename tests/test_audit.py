"""Journal structuré des commandes (lignes « CMD {json} ») lu par le moniteur."""

from __future__ import annotations

import json
import logging
import types

import pytest

from audit import command_options, log_command, log_event

from .conftest import FakeInteraction, invoke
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
