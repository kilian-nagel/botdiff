"""Historique des dernières parties d'un joueur."""

from __future__ import annotations

import asyncio
from pathlib import Path

import discord

from models import Match, PlayerRef

from .cards import build_game_card
from .utils import COLOR_INFO, dpm_url

BANNER_PATH = Path(__file__).parent.parent / "assets" / "history_banner.png"


async def build_history_embed(
    player: PlayerRef, matches: list[Match]
) -> tuple[list[discord.Embed], list[discord.File], discord.ui.View]:
    embeds: list[discord.Embed] = []
    files: list[discord.File] = []

    title = discord.Embed(title=f"📜  {player.display}", color=COLOR_INFO)
    if BANNER_PATH.exists():
        files.append(discord.File(str(BANNER_PATH), filename="history_banner.png"))
        title.set_image(url="attachment://history_banner.png")
    embeds.append(title)

    games = [(m, m.participant(player.puuid)) for m in matches]
    cards = await asyncio.gather(
        *(
            build_game_card(m, part, f"game_{i}.png", show_damage=False)
            for i, (m, part) in enumerate(games)
            if part is not None
        )
    )
    for embed, file in cards:
        embeds.append(embed)
        if file is not None:
            files.append(file)

    view = discord.ui.View()
    view.add_item(
        discord.ui.Button(
            label=f"DPM.LOL — {player.riot_id}",
            url=dpm_url(player.riot_id, player.tag),
            style=discord.ButtonStyle.link,
        )
    )
    return embeds, files, view
