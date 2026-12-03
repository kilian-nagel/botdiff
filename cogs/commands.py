"""Commandes slash."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.app_commands import locale_str as _
from discord.ext import commands

from embeds.leaderboard import build_leaderboard_embed
from embeds.match import build_match_embed
from embeds.utils import COLOR_INFO
from i18n import LANGUAGES, t
from leaderboard import TIMEZONE, Week
from services import (
    UserFacingError,
    load_history,
    load_profile,
    resolve_player,
    user_error_message,
)

if TYPE_CHECKING:
    from bot import BotDiff

logger = logging.getLogger("botdiff.commands")

AUTOCOMPLETE_LIMIT = 25  # maximum imposé par Discord

# Textes des commandes : en anglais, traduits pour les clients Discord en français (i18n.CommandTranslator).
RIOT_ID_DESC = _("Riot name of the player (e.g. Faker)")
TAG_DESC = _("Tagline (e.g. T1)")
TAG_OPTIONAL_DESC = _("Tagline (optional if the name is tracked and unique on the server)")


class CommandsCog(commands.Cog):
    def __init__(self, bot: BotDiff) -> None:
        self.bot = bot

    def lang(self, interaction: discord.Interaction) -> str:
        return self.bot.db.get_language(interaction.guild_id)

    async def cog_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        original = getattr(error, "original", error)
        if not isinstance(original, UserFacingError):
            logger.error(
                "Erreur dans /%s", interaction.command and interaction.command.name, exc_info=original
            )
        message = user_error_message(original, self.lang(interaction))
        if interaction.response.is_done():
            await interaction.followup.send(message)
        else:
            await interaction.response.send_message(message, ephemeral=True)

    # ── Gestion des joueurs suivis ──────────────────────────
    @app_commands.guild_only()
    @app_commands.command(name="add", description=_("Track a LoL player."))
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_DESC)
    async def add(self, interaction: discord.Interaction, riot_id: str, tag: str) -> None:
        assert interaction.guild_id is not None
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        if self.bot.db.add_player(player.riot_id, player.tag, player.puuid, interaction.guild_id):
            await interaction.followup.send(t(self.lang(interaction), "added", player=player.display))
        else:
            await interaction.followup.send(
                t(self.lang(interaction), "already_tracked", player=player.display)
            )

    @app_commands.guild_only()
    @app_commands.command(name="remove", description=_("Stop tracking a player."))
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def remove(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        tag = self._tracked_tag(interaction.guild_id, riot_id, tag)
        key = "removed" if self.bot.db.remove_player(riot_id, tag, interaction.guild_id) else "not_in_list"
        await interaction.response.send_message(t(self.lang(interaction), key, player=f"{riot_id}#{tag}"))

    @app_commands.guild_only()
    @app_commands.command(name="list", description=_("Show the tracked players."))
    async def list_players(self, interaction: discord.Interaction) -> None:
        assert interaction.guild_id is not None
        lang = self.lang(interaction)
        players = self.bot.db.list_players(interaction.guild_id)
        if not players:
            await interaction.response.send_message(t(lang, "list_empty"))
            return
        embed = discord.Embed(
            title=t(lang, "list_title"),
            description="\n".join(f"• **{p.ref.display}**" for p in players),
            color=COLOR_INFO,
        )
        embed.set_footer(text=t(lang, "list_footer", count=len(players)))
        await interaction.response.send_message(embed=embed)

    @app_commands.guild_only()
    @app_commands.command(
        name="leaderboard", description=_("This week's leaderboard: who played and won the most games.")
    )
    @app_commands.rename(semaine=_("week"))
    @app_commands.describe(semaine=_("Week to show (current week by default)"))
    @app_commands.choices(
        semaine=[
            app_commands.Choice(name=_("This week"), value=0),
            app_commands.Choice(name=_("Last week"), value=1),
        ]
    )
    async def leaderboard(
        self, interaction: discord.Interaction, semaine: app_commands.Choice[int] | None = None
    ) -> None:
        assert interaction.guild_id is not None
        weeks_ago = semaine.value if semaine else 0
        week = Week.containing(datetime.now(TIMEZONE), weeks_ago=weeks_ago)
        results = self.bot.db.results_between(interaction.guild_id, week.start, week.end)
        lang = self.lang(interaction)
        title = t(lang, "leaderboard_current" if weeks_ago == 0 else "leaderboard_last")
        await interaction.response.send_message(embed=build_leaderboard_embed(results, week, title, lang))

    # ── Administration ──────────────────────────────────────
    @app_commands.guild_only()
    @app_commands.command(
        name="setup_channel",
        description=_("Use this channel for end-of-game alerts."),
    )
    @app_commands.default_permissions(manage_guild=True)
    async def setup_channel(self, interaction: discord.Interaction) -> None:
        assert interaction.guild_id is not None and interaction.channel_id is not None
        self.bot.db.set_channel(interaction.guild_id, interaction.channel_id)
        await interaction.response.send_message(
            t(self.lang(interaction), "channel_set", channel=interaction.channel_id)
        )

    @app_commands.guild_only()
    @app_commands.command(name="language", description=_("Change the bot's language on this server."))
    @app_commands.rename(language=_("language"))
    @app_commands.describe(language=_("Language of the bot's messages"))
    @app_commands.choices(language=[app_commands.Choice(name=n, value=c) for c, n in LANGUAGES.items()])
    @app_commands.default_permissions(manage_guild=True)
    async def language(self, interaction: discord.Interaction, language: app_commands.Choice[str]) -> None:
        assert interaction.guild_id is not None
        self.bot.db.set_language(interaction.guild_id, language.value)
        await interaction.response.send_message(t(language.value, "language_set"))

    @app_commands.guild_only()
    @app_commands.command(
        name="test_alert",
        description=_("Simulate an end-of-game alert (to check how it looks)."),
    )
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_DESC)
    @app_commands.default_permissions(manage_guild=True)
    async def test_alert(self, interaction: discord.Interaction, riot_id: str, tag: str) -> None:
        lang = self.lang(interaction)
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        match_ids = await self.bot.riot.get_match_ids(player.puuid, count=1)
        if not match_ids:
            raise UserFacingError("no_recent_game", player=player.display)
        match = await self.bot.riot.get_match(match_ids[0])
        embeds, files, view = await build_match_embed(match, [player], lang=lang)
        await interaction.followup.send(
            content=t(lang, "game_finished", names=f"**{player.display}**"),
            embeds=embeds,
            files=files,
            view=view,
        )

    # ── Consultation ────────────────────────────────────────
    @app_commands.guild_only()
    @app_commands.command(name="history", description=_("Show a player's last 5 games."))
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def history(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        tag = self._tracked_tag(interaction.guild_id, riot_id, tag)
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        embeds, files, view = await load_history(self.bot.riot, player, self.lang(interaction))
        await interaction.followup.send(embeds=embeds, files=files, view=view)

    @app_commands.guild_only()
    @app_commands.command(name="profile", description=_("Show a player's full profile and stats."))
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def profile(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        tag = self._tracked_tag(interaction.guild_id, riot_id, tag)
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        embeds, files, view = await load_profile(
            self.bot.riot, self.bot.platform, player, self.lang(interaction)
        )
        await interaction.followup.send(embeds=embeds, files=files, view=view)

    def _tracked_tag(self, guild_id: int, riot_id: str, tag: str | None) -> str:
        """Tag donné, sinon celui du joueur suivi de ce pseudo s'il est le seul."""
        if tag:
            return tag
        tags = list(
            dict.fromkeys(
                p.tag for p in self.bot.db.list_players(guild_id) if p.riot_id.lower() == riot_id.lower()
            )
        )
        if len(tags) == 1:
            return tags[0]
        if not tags:
            raise UserFacingError("tag_unknown", name=riot_id)
        raise UserFacingError("tag_ambiguous", name=riot_id, tags=", ".join(f"#{tag}" for tag in tags))

    # ── Autocomplétion : joueurs suivis sur le serveur ─────
    @remove.autocomplete("riot_id")
    @history.autocomplete("riot_id")
    @profile.autocomplete("riot_id")
    async def _riot_id_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        if interaction.guild_id is None:
            return []
        names = dict.fromkeys(p.riot_id for p in self.bot.db.list_players(interaction.guild_id))
        return [app_commands.Choice(name=n, value=n) for n in names if current.lower() in n.lower()][
            :AUTOCOMPLETE_LIMIT
        ]

    @remove.autocomplete("tag")
    @history.autocomplete("tag")
    @profile.autocomplete("tag")
    async def _tag_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        if interaction.guild_id is None:
            return []
        riot_id = (getattr(interaction.namespace, "riot_id", None) or "").lower()
        tags = dict.fromkeys(
            p.tag
            for p in self.bot.db.list_players(interaction.guild_id)
            if not riot_id or p.riot_id.lower() == riot_id
        )
        return [app_commands.Choice(name=t, value=t) for t in tags if current.lower() in t.lower()][
            :AUTOCOMPLETE_LIMIT
        ]


async def setup(bot: BotDiff) -> None:
    await bot.add_cog(CommandsCog(bot))
