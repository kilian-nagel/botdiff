"""Tests de la boucle de tracking (détection des matchs, streaks, rangs)."""

from __future__ import annotations

import asyncio

import bot as botmod
from riot_api import RiotAPIError

from .conftest import PA, PB, button_labels, embeds_of, files_of, run_cycle


def players_by_puuid(b):
    return {p.puuid: p for p in b.db.get_all_players()}


async def test_premier_passage_initialise_sans_alerte(tracked_bot, channel) -> None:
    await run_cycle(tracked_bot)

    assert channel.sent == []
    players = players_by_puuid(tracked_bot)
    assert players[PA].last_match_id == "EUW1_100"
    assert (players[PA].solo_tier, players[PA].solo_rank) == ("GOLD", "I")
    assert (players[PB].solo_tier, players[PB].solo_rank) == ("SILVER", "II")


async def test_aucun_nouveau_match_aucune_alerte(tracked_bot, channel) -> None:
    await run_cycle(tracked_bot)
    await run_cycle(tracked_bot)
    assert channel.sent == []


async def test_premade_un_seul_message_et_changements_de_rang(tracked_bot, riot, channel) -> None:
    await run_cycle(tracked_bot)
    riot.match_ids = {PA: ["EUW1_200", "EUW1_100"], PB: ["EUW1_200", "EUW1_100"]}
    riot.ranks = {PA: ("PLATINUM", "IV"), PB: ("SILVER", "I")}

    await run_cycle(tracked_bot)

    alert, tier_up, division_up = channel.sent
    # Un seul message pour le match partagé, un embed par joueur suivi.
    assert "Alice#EUW" in alert["content"] and "Bob#EUW" in alert["content"]
    assert len(embeds_of(alert)) == 2
    assert files_of(alert) == ["match_0.png", "match_1.png"]
    assert button_labels(alert["view"]) == ["Profil", "Profil", "Détails", "DPM.LOL", "DPM.LOL"]
    # Changement de tier → bannière image.
    assert "MONTER" in embeds_of(tier_up)[0].description
    assert files_of(tier_up) == ["rank_change.png"]
    # Changement de division → simple texte.
    assert "rank up" in division_up["content"]

    players = players_by_puuid(tracked_bot)
    assert players[PA].last_match_id == "EUW1_200"
    assert players[PA].streak == 1
    assert (players[PA].solo_tier, players[PA].solo_rank) == ("PLATINUM", "IV")
    assert (players[PB].solo_tier, players[PB].solo_rank) == ("SILVER", "I")


async def test_remake_ne_compte_pas_dans_le_streak(tracked_bot, riot, channel) -> None:
    await run_cycle(tracked_bot)
    riot.match_ids[PB] = ["EUW1_301", "EUW1_300", "EUW1_250", "EUW1_100"]
    riot.ranks[PB] = ("BRONZE", "I")

    await run_cycle(tracked_bot)

    alerts = [m for m in channel.sent if m.get("view") is not None]
    # Ordre chronologique : remake, puis les 2 défaites.
    assert [embeds_of(m)[0].description.split("\n")[0] for m in alerts] == [
        "### 🏳️ Lux — Remake",
        "### 💀 Lux — Défaite",
        "### 💀 Lux — Défaite",
    ]
    assert players_by_puuid(tracked_bot)[PB].streak == -2
    assert "DESCENDRE" in embeds_of(channel.sent[-1])[0].description


async def test_streak_affiche_a_partir_de_3(tracked_bot, riot, db, channel) -> None:
    await run_cycle(tracked_bot)
    db.update_streak(PB, 1, -2)
    riot.match_ids[PB] = ["EUW1_300", "EUW1_100"]

    await run_cycle(tracked_bot)

    assert "streak: 3" in embeds_of(channel.sent[0])[0].description


async def test_erreur_api_sur_un_joueur_n_empeche_pas_les_autres(tracked_bot, riot, channel) -> None:
    await run_cycle(tracked_bot)
    riot.fail_match_ids[PA] = RiotAPIError(0, "réseau")
    riot.match_ids[PB] = ["EUW1_300", "EUW1_100"]

    await run_cycle(tracked_bot)

    assert len(channel.sent) == 1
    assert "Bob#EUW" in channel.sent[0]["content"]


async def test_erreur_imprevue_ne_fait_pas_planter_le_cycle(tracked_bot, riot, channel) -> None:
    """Régression : une exception non-Riot arrêtait définitivement la tasks.loop."""
    await run_cycle(tracked_bot)
    riot.fail_match_ids[PA] = KeyError("champ manquant")
    riot.match_ids[PB] = ["EUW1_300", "EUW1_100"]

    await run_cycle(tracked_bot)  # ne doit pas lever

    assert len(channel.sent) == 1
    assert "Bob#EUW" in channel.sent[0]["content"]


async def test_match_introuvable_n_empeche_pas_les_autres(tracked_bot, riot, channel) -> None:
    await run_cycle(tracked_bot)
    riot.match_ids[PB] = ["EUW1_300", "EUW1_999", "EUW1_100"]  # 999 n'existe pas

    await run_cycle(tracked_bot)

    assert len(channel.sent) == 1


async def test_sans_salon_configure_pas_d_alerte(bot, db, riot, channel) -> None:
    db.add_player("Alice", "EUW", PA, 1)
    await run_cycle(bot)
    riot.match_ids[PA] = ["EUW1_200", "EUW1_100"]
    await run_cycle(bot)
    assert channel.sent == []


async def test_la_boucle_redemarre_apres_un_plantage(bot, monkeypatch) -> None:
    calls = 0

    def boom():
        nonlocal calls
        calls += 1
        raise RuntimeError("boom")

    real_sleep = asyncio.sleep
    monkeypatch.setattr(botmod.asyncio, "sleep", lambda s: real_sleep(0))
    monkeypatch.setattr(bot.db, "get_all_players", boom)

    async def ready() -> None:
        return None

    monkeypatch.setattr(bot, "wait_until_ready", ready)

    bot.check_matches_loop.start()
    try:
        for _ in range(100):
            if calls >= 3:
                break
            await real_sleep(0.01)
    finally:
        bot.check_matches_loop.cancel()
    assert calls >= 3


def test_get_rank_value_ordre() -> None:
    assert botmod.get_rank_value("GOLD", "I") < botmod.get_rank_value("PLATINUM", "IV")
    assert botmod.get_rank_value("SILVER", "II") < botmod.get_rank_value("SILVER", "I")
    assert botmod.get_rank_value("MASTER", "I") < botmod.get_rank_value("CHALLENGER", "I")
