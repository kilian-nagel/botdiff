"""/list : joueurs suivis sur le serveur."""

from __future__ import annotations

import discord

from database import TrackedPlayer
from i18n import t

from .utils import COLOR_INFO


def build_list_embed(players: list[TrackedPlayer], lang: str) -> discord.Embed:
    embed = discord.Embed(
        title=t(lang, "list_title"),
        description="\n".join(
            f"• **{p.ref.display}**" + (f" — <@{p.discord_id}>" if p.discord_id else "") for p in players
        ),
        color=COLOR_INFO,
    )
    linked = sum(1 for p in players if p.discord_id)
    footer = t(lang, "list_footer", count=len(players))
    if linked:
        footer += t(lang, "list_footer_linked", count=linked)
    embed.set_footer(text=footer)
    return embed
