"""Tests de la liaison entre comptes suivis et membres Discord (/link, /unlink, /add membre, /list)."""

from __future__ import annotations

import types

import discord

from .conftest import GUILD_2, GUILD_ID, OTHER_USER_ID, PA, USER_ID, FakeInteraction, embeds_of, invoke


def member(user_id: int) -> types.SimpleNamespace:
    return types.SimpleNamespace(id=user_id, mention=f"<@{user_id}>")


def linked_id(db, puuid=PA, guild_id=GUILD_ID):
    return next(p.discord_id for p in db.list_players(guild_id) if p.puuid == puuid)


async def test_link_soi_meme(tracked_bot, cmds, db) -> None:
    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.link, it, "alice", None, None)

    assert it.sent[0]["content"] == f"🔗 **Alice#EUW** est maintenant lié à <@{USER_ID}>."
    assert it.sent[0]["allowed_mentions"].users is False  # pas de notification
    assert linked_id(db) == USER_ID


async def test_link_un_autre_membre_demande_gerer_le_serveur(tracked_bot, cmds, db) -> None:
    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.link, it, "Alice", "EUW", member(OTHER_USER_ID))
    assert "Gérer le serveur" in it.sent[0]["content"]
    assert it.sent[0]["ephemeral"] is True
    assert linked_id(db) is None

    it = FakeInteraction(tracked_bot, manage_guild=True)
    await invoke(cmds, cmds.link, it, "Alice", "EUW", member(OTHER_USER_ID))
    assert linked_id(db) == OTHER_USER_ID


async def test_link_compte_deja_lie_a_quelqu_un_d_autre(tracked_bot, cmds, db) -> None:
    db.link_discord(PA, GUILD_ID, OTHER_USER_ID)

    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.link, it, "Alice", None, None)
    assert it.sent[0]["content"] == f"❌ **Alice#EUW** est déjà lié à <@{OTHER_USER_ID}>."
    assert linked_id(db) == OTHER_USER_ID

    # Un admin peut réattribuer le compte.
    await invoke(cmds, cmds.link, FakeInteraction(tracked_bot, manage_guild=True), "Alice", None, None)
    assert linked_id(db) == USER_ID


async def test_link_joueur_non_suivi(tracked_bot, cmds) -> None:
    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.link, it, "Zed", "EUW", None)
    assert it.sent[0]["content"] == "❌ **Zed#EUW** n'est pas suivi sur ce serveur : ajoute-le avec `/add`."


async def test_unlink(tracked_bot, cmds, db) -> None:
    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.unlink, it, "Alice", None)
    assert it.sent[0]["content"] == "❌ **Alice#EUW** n'est lié à aucun membre."

    db.link_discord(PA, GUILD_ID, OTHER_USER_ID)
    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.unlink, it, "Alice", None)
    assert "seul ce membre" in it.sent[0]["content"]
    assert linked_id(db) == OTHER_USER_ID

    it = FakeInteraction(tracked_bot, user_id=OTHER_USER_ID)
    await invoke(cmds, cmds.unlink, it, "Alice", None)
    assert it.sent[0]["content"] == f"✂️ **Alice#EUW** n'est plus lié à <@{OTHER_USER_ID}>."
    assert linked_id(db) is None


async def test_add_avec_membre(bot, cmds, db) -> None:
    it = FakeInteraction(bot)
    await invoke(cmds, cmds.add, it, "Alice", "EUW", member(USER_ID))
    assert it.sent[0]["content"] == f"✅ **Alice#EUW** est maintenant surveillé !\n🔗 Lié à <@{USER_ID}>."
    assert linked_id(db) == USER_ID


async def test_add_avec_un_autre_membre_sans_permission(bot, cmds, db) -> None:
    it = FakeInteraction(bot)
    await invoke(cmds, cmds.add, it, "Alice", "EUW", member(OTHER_USER_ID))
    assert "Gérer le serveur" in it.sent[0]["content"]
    assert db.list_players(GUILD_ID) == []  # rien n'est ajouté


async def test_list_affiche_les_membres_lies(tracked_bot, cmds, db) -> None:
    db.link_discord(PA, GUILD_ID, USER_ID)
    it = FakeInteraction(tracked_bot)
    await invoke(cmds, cmds.list_players, it)
    (embed,) = embeds_of(it.sent[0])
    assert embed.description == f"• **Alice#EUW** — <@{USER_ID}>\n• **Bob#EUW**"
    assert embed.footer.text == "2 joueur(s), 1 lié(s) à un membre Discord"


def test_liaison_conservee_par_serveur(db) -> None:
    db.add_player("Alice", "EUW", PA, GUILD_ID)
    db.add_player("Alice", "EUW", PA, GUILD_2)
    db.link_discord(PA, GUILD_ID, USER_ID)
    assert db.find_player("alice", "euw", GUILD_ID).discord_id == USER_ID
    assert db.find_player("Alice", "EUW", GUILD_2).discord_id is None
    assert db.find_player("Bob", "EUW", GUILD_ID) is None


def test_autocompletion_sur_link_et_unlink(cmds) -> None:
    for command in (cmds.link, cmds.unlink):
        params = {p.name: p for p in command.parameters}
        assert params["riot_id"].autocomplete and params["tag"].autocomplete, command.name
    membre = {p.name: p for p in cmds.link.parameters}["membre"]
    assert membre.type is discord.AppCommandOptionType.user and not membre.required
