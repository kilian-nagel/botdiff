"""Bot Discord BotDiff : charge les cogs et enregistre les boutons persistants."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from audit import command_name, log_command, log_riot, mark_received
from database import Database
from embeds import utils as embed_utils
from embeds.views import MatchDetailsButton, ProfileButton
from i18n import CommandTranslator, VariantPicker
from lolalytics import Lolalytics
from riot_api import RiotAPI

logger = logging.getLogger("botdiff.bot")

EXTENSIONS = ("cogs.tracking", "cogs.commands", "cogs.prefix", "cogs.backup")
RIOT_STATS_INTERVAL_S = 60


class BotDiff(commands.Bot):
    def __init__(
        self,
        riot_api: RiotAPI,
        db: Database,
        platform: str = "euw1",
        message_content: bool = True,
        **kwargs: Any,
    ) -> None:
        intents = discord.Intents.default()
        # Commandes « $list » : intent privilégié, à activer sur le portail développeur Discord.
        intents.message_content = message_content
        super().__init__(command_prefix=commands.when_mentioned, intents=intents, **kwargs)
        self.riot = riot_api
        self.db = db
        self.platform = platform
        # Moyennes par champion et par rang (commande /champion).
        self.lolalytics = Lolalytics()
        # Formulations des messages : tirées au hasard, sans répéter les dernières (par serveur).
        self.variants = VariantPicker()

    async def setup_hook(self) -> None:
        for extension in EXTENSIONS:
            await self.load_extension(extension)
        # Boutons persistants : fonctionnent encore après un redémarrage.
        self.add_dynamic_items(ProfileButton, MatchDetailsButton)
        await self.tree.set_translator(CommandTranslator())
        self.tree.interaction_check = self._mark_received  # type: ignore[method-assign]
        await self.tree.sync()
        logger.info("Commandes slash synchronisées.")
        self._riot_stats_task = asyncio.create_task(self._publish_riot_stats())

    async def _publish_riot_stats(self) -> None:
        """Toutes les minutes : une ligne RIOT {json} (utilisation de l'API et quotas de la clé)."""
        limits = ",".join(f"{n}:{int(w) if w == int(w) else w}" for n, w in self.riot.limiter.limits)
        while True:
            await asyncio.sleep(RIOT_STATS_INTERVAL_S)
            try:
                log_riot({**self.riot.stats.snapshot(), "local_limits": limits})
            except Exception:  # la publication ne doit jamais arrêter le bot
                logger.exception("Statistiques API Riot non publiées")

    @staticmethod
    async def _mark_received(interaction: discord.Interaction) -> bool:
        """Premier point de passage d'une commande slash : on note l'heure de réception (mesure des durées)."""
        mark_received(interaction)
        return True

    async def on_app_command_completion(
        self, interaction: discord.Interaction, command: app_commands.Command | app_commands.ContextMenu
    ) -> None:
        log_command(interaction, command_name(command), source="slash")

    async def on_ready(self) -> None:
        logger.info("Connecté en tant que %s (ID: %s)", self.user, self.user and self.user.id)

    async def close(self) -> None:
        task = getattr(self, "_riot_stats_task", None)
        if task is not None:
            task.cancel()
        await super().close()  # décharge les cogs (arrête la boucle de suivi)
        await self.riot.close()
        await self.lolalytics.close()
        await embed_utils.close_session()
        self.db.close()
