"""Sauvegarde de la base : chaque nuit (et à chaque démarrage), envoyée dans un salon Discord.

La copie est faite avec l'API de sauvegarde de SQLite (cohérente même pendant que le bot
écrit), compressée en gzip, puis postée par webhook dans un salon privé (#saves sur le
serveur de dev). Sans la variable BACKUP_WEBHOOK, rien n'est envoyé.

Restauration : voir docs/installation.md.
"""

from __future__ import annotations

import gzip
import io
import logging
import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from datetime import time as dtime
from typing import TYPE_CHECKING

import discord
from discord.ext import commands, tasks

from embeds import utils as embed_utils
from leaderboard import TIMEZONE

if TYPE_CHECKING:
    from bot import BotDiff
    from database import Database

logger = logging.getLogger("botdiff.backup")

BACKUP_TIME = dtime(hour=4, tzinfo=TIMEZONE)
MAX_FILE_BYTES = 10 * 1024 * 1024  # limite d'un fichier envoyé par webhook


@dataclass(frozen=True)
class Backup:
    filename: str
    data: bytes  # base SQLite compressée (gzip)
    players: int
    guilds: int
    goals: int
    games: int
    raw_size: int


def _count(conn: sqlite3.Connection, sql: str) -> int:
    try:
        return conn.execute(sql).fetchone()[0]
    except sqlite3.OperationalError:  # table absente (ancienne base)
        return 0


def standalone(raw: bytes) -> bytes:
    """Base en mode classique (rollback journal) : la copie d'une base WAL garde l'en-tête WAL (octets 18 et 19
    à 2), qui empêche de l'ouvrir en mémoire ou sans son fichier -wal. Le contenu est déjà complet."""
    if len(raw) > 19 and raw[18] == 2 and raw[19] == 2:
        fixed = bytearray(raw)
        fixed[18] = fixed[19] = 1
        return bytes(fixed)
    return raw


def make_backup(db: Database, now: datetime) -> Backup:
    """Copie cohérente de la base, compressée, avec quelques chiffres pour le message."""
    copy = sqlite3.connect(":memory:")
    try:
        db.conn.backup(copy)
        raw = standalone(copy.serialize())
        players = _count(copy, "SELECT COUNT(*) FROM tracked_players")
        guilds = _count(copy, "SELECT COUNT(DISTINCT guild_id) FROM tracked_players")
        goals = _count(copy, "SELECT COUNT(*) FROM goals WHERE status = 'active'")
        games = _count(copy, "SELECT COUNT(*) FROM match_results")
    finally:
        copy.close()
    data = gzip.compress(raw, mtime=0)
    filename = f"botdiff-{now:%Y-%m-%d-%H%M}.db.gz"
    return Backup(filename, data, players, guilds, goals, games, len(raw))


def _size(n: int) -> str:
    return f"{n / 1024:.0f} Ko" if n < 1024 * 1024 else f"{n / 1024 / 1024:.1f} Mo"


def backup_message(backup: Backup, reason: str) -> str:
    return (
        f"💾 **Sauvegarde {reason}** · {backup.players} joueur(s) suivi(s) sur {backup.guilds} serveur(s)"
        f" · {backup.goals} objectif(s) en cours · {backup.games} partie(s) enregistrée(s)\n"
        f"-# Base {_size(backup.raw_size)}, compressée {_size(len(backup.data))}"
    )


class BackupCog(commands.Cog):
    def __init__(self, bot: BotDiff, webhook_url: str | None = None) -> None:
        self.bot = bot
        self.webhook_url = webhook_url if webhook_url is not None else os.getenv("BACKUP_WEBHOOK", "")
        self._startup_done = False

    async def cog_load(self) -> None:
        if not self.webhook_url:
            logger.info("BACKUP_WEBHOOK absent : pas de sauvegarde de la base.")
            return
        self.nightly_backup.start()

    async def cog_unload(self) -> None:
        self.nightly_backup.cancel()

    @tasks.loop(time=BACKUP_TIME)
    async def nightly_backup(self) -> None:
        await self.send_backup("quotidienne")

    @nightly_backup.before_loop
    async def _before(self) -> None:
        await self.bot.wait_until_ready()

    @commands.Cog.listener()
    async def on_ready(self) -> None:
        # Une sauvegarde à chaque démarrage (donc après chaque déploiement), une seule fois.
        if self.webhook_url and not self._startup_done:
            self._startup_done = True
            await self.send_backup("au démarrage")

    async def send_backup(self, reason: str) -> bool:
        """Envoie une sauvegarde dans le salon ; False si elle n'a pas pu partir."""
        try:
            backup = make_backup(self.bot.db, datetime.now(TIMEZONE))
        except sqlite3.Error:
            logger.exception("Impossible de copier la base pour la sauvegarde.")
            return False
        if len(backup.data) > MAX_FILE_BYTES:
            logger.error("Sauvegarde trop lourde pour Discord (%s).", _size(len(backup.data)))
            return False
        try:
            webhook = discord.Webhook.from_url(self.webhook_url, session=embed_utils.get_session())
            await webhook.send(
                backup_message(backup, reason),
                file=discord.File(io.BytesIO(backup.data), filename=backup.filename),
                allowed_mentions=discord.AllowedMentions.none(),
            )
        except (discord.HTTPException, ValueError) as exc:
            logger.error("Impossible d'envoyer la sauvegarde : %s", exc)
            return False
        logger.info("Sauvegarde envoyée (%s, %s).", backup.filename, _size(len(backup.data)))
        return True


async def setup(bot: BotDiff) -> None:
    await bot.add_cog(BackupCog(bot))
