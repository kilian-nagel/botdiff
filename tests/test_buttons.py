"""Tests des boutons persistants (Profil / Détails)."""

from __future__ import annotations

import re

import discord

from embeds.match import MatchDetailsButton, MatchDetailsView, build_team_details_embed
from embeds.profile import ProfileButton

from .conftest import MATCHES, PA, PB, FakeInteraction

LONG_PUUID = "a" * 40 + "-B_" + "c" * 35  # format réel : 78 caractères


async def rebuild_from_custom_id(cls, item, interaction):
    """Simule un redémarrage : discord.py reconstruit le bouton à partir de son seul custom_id."""
    match = re.fullmatch(cls.__discord_ui_compiled_template__, item.custom_id)
    assert match is not None, f"custom_id {item.custom_id!r} ne correspond pas au template"
    return await cls.from_custom_id(interaction, item.item, match)


def test_custom_ids_valides_pour_discord() -> None:
    match = dict(MATCHES["EUW1_200"], metadata={"matchId": "EUW1_7123456789"})
    view = MatchDetailsView(match, [{"riot_id": "Foo Bar", "tag": "EUW", "puuid": LONG_PUUID}])
    persistent = [c for c in view.children if isinstance(c, (ProfileButton, MatchDetailsButton))]
    assert [c.custom_id for c in persistent] == [f"profile:{LONG_PUUID}", "details:EUW1_7123456789"]
    for c in persistent:
        assert len(c.custom_id) <= 100
    assert view.timeout is None
    # Le bouton DPM.LOL est un lien (pas de custom_id).
    link = view.children[-1]
    assert link.style is discord.ButtonStyle.link
    assert link.url == "https://dpm.lol/FooBar-EUW"


async def test_bouton_details_apres_redemarrage(tracked_bot) -> None:
    view = MatchDetailsView(MATCHES["EUW1_200"], [{"riot_id": "Alice", "tag": "EUW", "puuid": PA}])
    details = next(c for c in view.children if isinstance(c, MatchDetailsButton))

    it = FakeInteraction(tracked_bot)
    rebuilt = await rebuild_from_custom_id(MatchDetailsButton, details, it)
    await rebuilt.callback(it)

    embed = it.sent[0]["embed"]
    assert embed.title == "📊 Détails des Équipes"
    # Alice et Bob sont suivis sur ce serveur → en gras ; Garen non.
    lines = embed.description.split("\n")
    assert lines[1].startswith("🔹 **`Ahri")
    assert lines[2].startswith("🔹 **`Lux")
    assert lines[4].startswith("🔸 `Garen")


async def test_bouton_details_match_introuvable(tracked_bot) -> None:
    it = FakeInteraction(tracked_bot)
    await MatchDetailsButton("EUW1_999").callback(it)
    assert "Impossible de charger" in it.sent[0]["content"]
    assert it.sent[0]["ephemeral"] is True


async def test_bouton_profil_apres_redemarrage(bot, riot) -> None:
    riot.match_ids[PB] = ["EUW1_301", "EUW1_200"]
    riot.accounts[PB] = ("BobRenommé", "NEW")  # le pseudo a changé depuis l'alerte

    it = FakeInteraction(bot)
    rebuilt = await rebuild_from_custom_id(ProfileButton, ProfileButton(PB), it)
    await rebuilt.callback(it)

    assert it.deferred
    assert it.sent[0]["embed"].author.name == "BobRenommé#NEW"


async def test_bouton_profil_erreur(bot) -> None:
    it = FakeInteraction(bot)
    await ProfileButton("puuid-inconnu").callback(it)
    assert "Impossible de charger le profil" in it.sent[0]["content"]


def test_details_embed_barres_de_degats() -> None:
    embed = build_team_details_embed(MATCHES["EUW1_200"], set())
    lines = embed.description.split("\n")
    assert "🟦🟦🟦🟦" in lines[1]  # max de dégâts → barre pleine
    assert "🟥🟥⬛⬛" in lines[4]  # 9k / 20k → 2 cases sur 4
    assert "**" not in embed.description


def test_boutons_enregistres_au_demarrage() -> None:
    import inspect

    import bot as botmod

    src = inspect.getsource(botmod.BotDiff.setup_hook)
    assert "add_dynamic_items(ProfileButton, MatchDetailsButton)" in src
