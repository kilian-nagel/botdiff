"""Embed du classement hebdomadaire."""

from __future__ import annotations

import discord

from database import PlayerResults
from i18n import DEFAULT_LANGUAGE, format_day, plural, t
from leaderboard import Week, rank_by_games, rank_by_wins

from .utils import COLOR_INFO

MAX_LINES = 10
MEDALS = ("🥇", "🥈", "🥉")


def format_week(week: Week, lang: str = DEFAULT_LANGUAGE) -> str:
    """« Semaine du 30 novembre au 6 décembre 2026 » / « Week of Nov 30 – Dec 6, 2026 »."""
    end = format_day(lang, week.sunday)
    end += f", {week.sunday.year}" if lang == "en" else f" {week.sunday.year}"
    return t(lang, "week", start=format_day(lang, week.monday), end=end)


def _place(index: int) -> str:
    return MEDALS[index] if index < len(MEDALS) else f"`{index + 1}.`"


def _games_line(i: int, r: PlayerResults, lang: str) -> str:
    return t(
        lang,
        "games_line",
        place=_place(i),
        player=r.ref.display,
        games=plural(lang, r.games, "game"),
        wins=r.wins,
        losses=r.losses,
    )


def _wins_line(i: int, r: PlayerResults, lang: str) -> str:
    return t(
        lang,
        "wins_line",
        place=_place(i),
        player=r.ref.display,
        wins=plural(lang, r.wins, "win"),
        winrate=r.winrate,
    )


def build_leaderboard_embed(
    results: list[PlayerResults], week: Week, title: str, lang: str = DEFAULT_LANGUAGE
) -> discord.Embed:
    embed = discord.Embed(title=title, description=format_week(week, lang), color=COLOR_INFO)
    if not results:
        embed.description += "\n\n" + t(lang, "leaderboard_empty")
    else:
        by_games = rank_by_games(results)[:MAX_LINES]
        by_wins = rank_by_wins(results)[:MAX_LINES]
        embed.add_field(
            name=t(lang, "most_games"),
            value="\n".join(_games_line(i, r, lang) for i, r in enumerate(by_games)),
            inline=False,
        )
        embed.add_field(
            name=t(lang, "most_wins"),
            value="\n".join(_wins_line(i, r, lang) for i, r in enumerate(by_wins)) or t(lang, "no_wins"),
            inline=False,
        )
    embed.set_footer(text=t(lang, "leaderboard_footer"))
    return embed
