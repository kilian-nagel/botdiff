"""Bot Discord BotDiff : charge les cogs et enregistre les boutons persistants."""

from __future__ import annotations

import logging
from typing import Any

import discord
from discord import app_commands
from discord.ext import commands

from audit import command_name, log_command
from database import Database
from embeds import utils as embed_utils
from embeds.views import MatchDetailsButton, ProfileButton
from i18n import CommandTranslator, VariantPicker
from riot_api import RiotAPI

logger = logging.getLogger("botdiff.bot")

EXTENSIONS = ("cogs.tracking", "cogs.commands", "cogs.prefix")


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
        # Formulations des messages : tirées au hasard, sans répéter les dernières (par serveur).
        self.variants = VariantPicker()

    async def setup_hook(self) -> None:
        for extension in EXTENSIONS:
            await self.load_extension(extension)
        # Boutons persistants : fonctionnent encore après un redémarrage.
        self.add_dynamic_items(ProfileButton, MatchDetailsButton)
        await self.tree.set_translator(CommandTranslator())
        await self.tree.sync()
        logger.info("Commandes slash synchronisées.")

    async def on_app_command_completion(
        self, interaction: discord.Interaction, command: app_commands.Command | app_commands.ContextMenu
    ) -> None:
        log_command(interaction, command_name(command), source="slash")

    async def on_ready(self) -> None:
        logger.info("Connecté en tant que %s (ID: %s)", self.user, self.user and self.user.id)

    async def close(self) -> None:
        await super().close()  # décharge les cogs (arrête la boucle de suivi)
        await self.riot.close()
        await embed_utils.close_session()
        self.db.close()
