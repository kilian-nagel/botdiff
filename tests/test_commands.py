"""Tests des commandes slash."""

from __future__ import annotations

import bot as botmod

from .conftest import GUILD_ID, PA, PB, FakeInteraction, button_labels, embeds_of, files_of


async def test_add(bot, db) -> None:
    it = FakeInteraction(bot)
    await botmod.add.callback(it, "Alice", "EUW")
    assert it.deferred
    assert "maintenant surveillé" in it.sent[0]["content"]
    assert [p.puuid for p in db.list_players(GUILD_ID)] == [PA]


async def test_add_doublon(bot) -> None:
    await botmod.add.callback(FakeInteraction(bot), "Alice", "EUW")
    it = FakeInteraction(bot)
    await botmod.add.callback(it, "Alice", "EUW")
    assert "déjà dans la liste" in it.sent[0]["content"]


async def test_add_joueur_inconnu(bot, db) -> None:
    it = FakeInteraction(bot)
    await botmod.add.callback(it, "Inconnu", "EUW")
    assert "Impossible de résoudre" in it.sent[0]["content"]
    assert db.list_players(GUILD_ID) == []


async def test_remove(tracked_bot, db) -> None:
    it = FakeInteraction(tracked_bot)
    await botmod.remove.callback(it, "bob", "euw")
    assert "retiré" in it.sent[0]["content"]
    assert [p.puuid for p in db.list_players(GUILD_ID)] == [PA]

    it = FakeInteraction(tracked_bot)
    await botmod.remove.callback(it, "Bob", "EUW")
    assert "n'est pas dans la liste" in it.sent[0]["content"]


async def test_list_vide(bot) -> None:
    it = FakeInteraction(bot)
    await botmod.list_players.callback(it)
    assert "Aucun joueur" in it.sent[0]["content"]


async def test_list(tracked_bot) -> None:
    it = FakeInteraction(tracked_bot)
    await botmod.list_players.callback(it)
    embed = it.sent[0]["embed"]
    assert embed.description == "• **Alice#EUW**\n• **Bob#EUW**"
    assert embed.footer.text == "2 joueur(s)"


async def test_setup_channel(bot, db) -> None:
    it = FakeInteraction(bot)
    await botmod.setup_channel.callback(it)
    assert db.get_channel(GUILD_ID) == it.channel_id


async def test_history(bot, riot) -> None:
    riot.match_ids[PA] = ["EUW1_200", "EUW1_100"]
    it = FakeInteraction(bot)
    await botmod.history.callback(it, "Alice", "EUW")
    msg = it.sent[0]
    # Bannière + une carte par partie.
    assert len(embeds_of(msg)) == 3
    assert "game_0.png" in files_of(msg)


async def test_history_sans_partie(bot, riot) -> None:
    riot.match_ids[PA] = []
    it = FakeInteraction(bot)
    await botmod.history.callback(it, "Alice", "EUW")
    assert "Aucune partie" in it.sent[0]["content"]


async def test_profile(bot, riot) -> None:
    riot.match_ids[PB] = ["EUW1_301", "EUW1_200"]
    it = FakeInteraction(bot)
    await botmod.profile.callback(it, "Bob", "EUW")
    embed = it.sent[0]["embed"]
    assert embed.author.name == "Bob#EUW"
    assert [f.name for f in embed.fields][:3] == ["🏆 Ranked Solo/Duo", "⚔️ Ranked Flex", "📊 Moyennes (2 parties)"]
    assert files_of(it.sent[0]) == ["rank.png", "champs.png"]


async def test_test_alert(bot, riot) -> None:
    riot.match_ids[PA] = ["EUW1_200"]
    it = FakeInteraction(bot)
    await botmod.test_alert.callback(it, "Alice", "EUW")
    msg = it.sent[0]
    assert "Alice#EUW" in msg["content"]
    assert button_labels(msg["view"]) == ["Profil", "Détails", "DPM.LOL"]
