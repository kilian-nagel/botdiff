"""Carte d'une partie pour un joueur (alerte de fin de partie et historique)."""

from __future__ import annotations

import discord

from i18n import DEFAULT_LANGUAGE, t
from models import Match, Participant

from . import images, utils
from .utils import COLOR_LOSS, COLOR_REMAKE, COLOR_WIN, DDRAGON_CHAMPION_ICON

STREAK_DISPLAY_MIN = 3


def _streak_line(streak: int) -> str:
    if streak >= STREAK_DISPLAY_MIN:
        return f"🔥 Win streak : {streak}\n"
    if streak <= -STREAK_DISPLAY_MIN:
        return f"🥶 Lose streak : {-streak}\n"
    return ""


async def build_game_card(
    match: Match,
    participant: Participant,
    image_name: str,
    *,
    show_damage: bool = True,
    streak: int = 0,
    lp_line: str = "",
    lang: str = DEFAULT_LANGUAGE,
) -> tuple[discord.Embed, discord.File | None]:
    p = participant
    if match.is_remake(p):
        color, result, emoji = COLOR_REMAKE, "Remake", "🏳️"
    elif p.win:
        color, result, emoji = COLOR_WIN, t(lang, "victory"), "🏆"
    else:
        color, result, emoji = COLOR_LOSS, t(lang, "defeat"), "💀"

    cs_per_min = p.cs / max(match.duration / 60, 1)
    stats = [f"CS {p.cs} ({cs_per_min:.1f}/min)"]
    if show_damage:
        stats.append(t(lang, "damage", damage=f"{p.damage:,}"))
    stats.append(f"👁 {p.vision}")

    embed = discord.Embed(
        color=color,
        description=(
            f"### {emoji} {p.champion} — {result}\n"
            f"{lp_line}"
            f"{_streak_line(streak)}"
            f"**{p.kills} / {p.deaths} / {p.assists}**  ({p.kda:.2f} KDA)\n" + "  •  ".join(stats)
        ),
    )
    version = await utils.get_ddragon_version()
    embed.set_thumbnail(url=DDRAGON_CHAMPION_ICON.format(version=version, champion=p.champion))
    embed.set_footer(
        text=f"{utils.queue_name(match.queue_id, lang)}  •  {utils.format_duration(match.duration)}"
    )

    file = None
    strip = await images.build_game_strip(p)
    if strip is not None:
        file = discord.File(strip, filename=image_name)
        embed.set_image(url=f"attachment://{image_name}")
    return embed, file
