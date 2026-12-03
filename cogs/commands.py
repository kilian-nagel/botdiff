"""Commandes slash."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import TYPE_CHECKING

import discord
from discord import app_commands
from discord.ext import commands

from database import TrackedPlayer
from embeds.leaderboard import build_leaderboard_embed
from embeds.match import build_match_embed
from embeds.utils import COLOR_INFO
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

RIOT_ID_DESC = "Nom Riot du joueur (ex : Faker)"
TAG_DESC = "Tagline (ex : T1)"
TAG_OPTIONAL_DESC = "Tagline (facultatif si le pseudo est suivi et unique sur le serveur)"
MEMBER_DESC = "Membre Discord à lier (par défaut, toi)"

# Les messages citent des membres sans les notifier.
NO_PING = discord.AllowedMentions.none()


def _can_manage_guild(interaction: discord.Interaction) -> bool:
    permissions = getattr(interaction, "permissions", None)
    return bool(permissions and permissions.manage_guild)


class CommandsCog(commands.Cog):
    def __init__(self, bot: BotDiff) -> None:
        self.bot = bot

    async def cog_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ) -> None:
        original = getattr(error, "original", error)
        if not isinstance(original, UserFacingError):
            logger.error(
                "Erreur dans /%s", interaction.command and interaction.command.name, exc_info=original
            )
        message = user_error_message(original)
        if interaction.response.is_done():
            await interaction.followup.send(message, allowed_mentions=NO_PING)
        else:
            await interaction.response.send_message(message, ephemeral=True, allowed_mentions=NO_PING)

    # ── Gestion des joueurs suivis ──────────────────────────
    @app_commands.guild_only()
    @app_commands.command(name="add", description="Ajouter un joueur LoL à la surveillance.")
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_DESC, membre="Membre Discord à lier (facultatif)")
    async def add(
        self,
        interaction: discord.Interaction,
        riot_id: str,
        tag: str,
        membre: discord.Member | None = None,
    ) -> None:
        assert interaction.guild_id is not None
        if membre is not None:
            self._check_can_link(interaction, None, membre.id)
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        if self.bot.db.add_player(player.riot_id, player.tag, player.puuid, interaction.guild_id):
            message = f"✅ **{player.display}** est maintenant surveillé !"
        else:
            message = f"⚠️ **{player.display}** est déjà dans la liste de surveillance."
        if membre is not None:
            tracked = self.bot.db.find_player(player.riot_id, player.tag, interaction.guild_id)
            assert tracked is not None
            self._check_can_link(interaction, tracked, membre.id)
            self.bot.db.link_discord(tracked.puuid, interaction.guild_id, membre.id)
            message += f"\n🔗 Lié à <@{membre.id}>."
        await interaction.followup.send(message, allowed_mentions=NO_PING)

    @app_commands.guild_only()
    @app_commands.command(name="remove", description="Retirer un joueur de la surveillance.")
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def remove(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        tag = self._tracked_tag(interaction.guild_id, riot_id, tag)
        if self.bot.db.remove_player(riot_id, tag, interaction.guild_id):
            await interaction.response.send_message(f"🗑️ **{riot_id}#{tag}** a été retiré de la surveillance.")
        else:
            await interaction.response.send_message(f"⚠️ **{riot_id}#{tag}** n'est pas dans la liste.")

    # ── Liaison avec les membres Discord ────────────────────
    @app_commands.guild_only()
    @app_commands.command(name="link", description="Lier un compte LoL suivi à un membre Discord.")
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC, membre=MEMBER_DESC)
    async def link(
        self,
        interaction: discord.Interaction,
        riot_id: str,
        tag: str | None = None,
        membre: discord.Member | None = None,
    ) -> None:
        assert interaction.guild_id is not None
        player = self._tracked_player(interaction.guild_id, riot_id, tag)
        member_id = (membre or interaction.user).id
        self._check_can_link(interaction, player, member_id)
        self.bot.db.link_discord(player.puuid, interaction.guild_id, member_id)
        await interaction.response.send_message(
            f"🔗 **{player.ref.display}** est maintenant lié à <@{member_id}>.", allowed_mentions=NO_PING
        )

    @app_commands.guild_only()
    @app_commands.command(name="unlink", description="Délier un compte LoL suivi de son membre Discord.")
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def unlink(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        player = self._tracked_player(interaction.guild_id, riot_id, tag)
        if player.discord_id is None:
            raise UserFacingError(f"**{player.ref.display}** n'est lié à aucun membre.")
        if player.discord_id != interaction.user.id and not _can_manage_guild(interaction):
            raise UserFacingError(
                f"**{player.ref.display}** est lié à <@{player.discord_id}> : seul ce membre"
                " ou un membre avec la permission « Gérer le serveur » peut le délier."
            )
        self.bot.db.link_discord(player.puuid, interaction.guild_id, None)
        await interaction.response.send_message(
            f"✂️ **{player.ref.display}** n'est plus lié à <@{player.discord_id}>.", allowed_mentions=NO_PING
        )

    def _check_can_link(
        self, interaction: discord.Interaction, player: TrackedPlayer | None, member_id: int
    ) -> None:
        """On se lie soi-même ; lier quelqu'un d'autre ou reprendre un compte lié demande « Gérer le serveur »."""
        if _can_manage_guild(interaction):
            return
        if member_id != interaction.user.id:
            raise UserFacingError(
                "Seuls les membres avec la permission « Gérer le serveur » peuvent lier un compte"
                " à quelqu'un d'autre."
            )
        if player is not None and player.discord_id not in (None, member_id):
            raise UserFacingError(f"**{player.ref.display}** est déjà lié à <@{player.discord_id}>.")

    @app_commands.guild_only()
    @app_commands.command(name="list", description="Afficher la liste des joueurs surveillés.")
    async def list_players(self, interaction: discord.Interaction) -> None:
        assert interaction.guild_id is not None
        players = self.bot.db.list_players(interaction.guild_id)
        if not players:
            await interaction.response.send_message(
                "📋 Aucun joueur surveillé pour le moment.\nUtilise `/add` pour en ajouter."
            )
            return
        embed = discord.Embed(
            title="📋  Joueurs surveillés",
            description="\n".join(
                f"• **{p.ref.display}**" + (f" — <@{p.discord_id}>" if p.discord_id else "") for p in players
            ),
            color=COLOR_INFO,
        )
        linked = sum(1 for p in players if p.discord_id)
        footer = f"{len(players)} joueur(s)"
        if linked:
            footer += f", {linked} lié(s) à un membre Discord"
        embed.set_footer(text=footer)
        await interaction.response.send_message(embed=embed)

    @app_commands.guild_only()
    @app_commands.command(
        name="leaderboard", description="Classement de la semaine : qui a joué et gagné le plus de parties."
    )
    @app_commands.describe(semaine="Semaine à afficher (par défaut, la semaine en cours)")
    @app_commands.choices(
        semaine=[
            app_commands.Choice(name="Cette semaine", value=0),
            app_commands.Choice(name="Semaine dernière", value=1),
        ]
    )
    async def leaderboard(
        self, interaction: discord.Interaction, semaine: app_commands.Choice[int] | None = None
    ) -> None:
        assert interaction.guild_id is not None
        weeks_ago = semaine.value if semaine else 0
        week = Week.containing(datetime.now(TIMEZONE), weeks_ago=weeks_ago)
        results = self.bot.db.results_between(interaction.guild_id, week.start, week.end)
        title = "🏆  Classement de la semaine" if weeks_ago == 0 else "📅  Classement de la semaine dernière"
        await interaction.response.send_message(embed=build_leaderboard_embed(results, week, title))

    # ── Administration ──────────────────────────────────────
    @app_commands.guild_only()
    @app_commands.command(
        name="setup_channel",
        description="Définir ce salon comme canal d'alertes de fin de partie.",
    )
    @app_commands.default_permissions(manage_guild=True)
    async def setup_channel(self, interaction: discord.Interaction) -> None:
        assert interaction.guild_id is not None and interaction.channel_id is not None
        self.bot.db.set_channel(interaction.guild_id, interaction.channel_id)
        await interaction.response.send_message(
            f"📢 Les alertes de fin de partie seront envoyées dans <#{interaction.channel_id}>."
        )

    @app_commands.guild_only()
    @app_commands.command(
        name="test_alert",
        description="Simuler une alerte de fin de partie (pour tester le rendu).",
    )
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_DESC)
    @app_commands.default_permissions(manage_guild=True)
    async def test_alert(self, interaction: discord.Interaction, riot_id: str, tag: str) -> None:
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        match_ids = await self.bot.riot.get_match_ids(player.puuid, count=1)
        if not match_ids:
            raise UserFacingError(f"Aucune partie récente pour **{player.display}**.")
        match = await self.bot.riot.get_match(match_ids[0])
        embeds, files, view = await build_match_embed(match, [player])
        await interaction.followup.send(
            content=f"🎮 **{player.display}** vient de terminer une partie !",
            embeds=embeds,
            files=files,
            view=view,
        )

    # ── Consultation ────────────────────────────────────────
    @app_commands.guild_only()
    @app_commands.command(name="history", description="Afficher les 5 dernières parties d'un joueur.")
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def history(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        tag = self._tracked_tag(interaction.guild_id, riot_id, tag)
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        embeds, files, view = await load_history(self.bot.riot, player)
        await interaction.followup.send(embeds=embeds, files=files, view=view)

    @app_commands.guild_only()
    @app_commands.command(
        name="profile", description="Afficher le profil complet et les statistiques d'un joueur."
    )
    @app_commands.describe(riot_id=RIOT_ID_DESC, tag=TAG_OPTIONAL_DESC)
    async def profile(self, interaction: discord.Interaction, riot_id: str, tag: str | None = None) -> None:
        assert interaction.guild_id is not None
        tag = self._tracked_tag(interaction.guild_id, riot_id, tag)
        await interaction.response.defer(thinking=True)
        player = await resolve_player(self.bot.riot, riot_id, tag)
        embeds, files, view = await load_profile(self.bot.riot, self.bot.platform, player)
        await interaction.followup.send(embeds=embeds, files=files, view=view)

    def _tracked_player(self, guild_id: int, riot_id: str, tag: str | None) -> TrackedPlayer:
        tag = self._tracked_tag(guild_id, riot_id, tag)
        player = self.bot.db.find_player(riot_id, tag, guild_id)
        if player is None:
            raise UserFacingError(
                f"**{riot_id}#{tag}** n'est pas suivi sur ce serveur : ajoute-le avec `/add`."
            )
        return player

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
            raise UserFacingError(f"**{riot_id}** n'est pas suivi sur ce serveur : précise son tag.")
        options = ", ".join(f"#{t}" for t in tags)
        raise UserFacingError(
            f"Plusieurs joueurs suivis s'appellent **{riot_id}** ({options}) : précise le tag."
        )

    # ── Autocomplétion : joueurs suivis sur le serveur ─────
    @remove.autocomplete("riot_id")
    @link.autocomplete("riot_id")
    @unlink.autocomplete("riot_id")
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
    @link.autocomplete("tag")
    @unlink.autocomplete("tag")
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
