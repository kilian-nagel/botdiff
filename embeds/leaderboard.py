"""Embeds du classement hebdomadaire et des awards de la semaine."""

from __future__ import annotations

from datetime import date

import discord

from database import PlayedGame, PlayerResults
from leaderboard import Week, compute_awards, rank_by_games, rank_by_wins

from .utils import COLOR_INFO

COLOR_AWARDS = 0xFFD700

MAX_LINES = 10
MEDALS = ("🥇", "🥈", "🥉")
MONTHS = (
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
)  # fmt: skip


def _plural(count: int, word: str) -> str:
    return f"{count} {word}{'s' if count > 1 else ''}"


def _day(d: date) -> str:
    return f"{d.day} {MONTHS[d.month - 1]}"


def format_week(week: Week) -> str:
    """« du 30 novembre au 6 décembre 2026 »."""
    return f"du {_day(week.monday)} au {_day(week.sunday)} {week.sunday.year}"


def _place(index: int) -> str:
    return MEDALS[index] if index < len(MEDALS) else f"`{index + 1}.`"


def _games_line(i: int, r: PlayerResults) -> str:
    return f"{_place(i)} **{r.ref.display}** — {_plural(r.games, 'partie')} ({r.wins}V / {r.losses}D)"


def _wins_line(i: int, r: PlayerResults) -> str:
    return f"{_place(i)} **{r.ref.display}** — {_plural(r.wins, 'victoire')} ({r.winrate:.0%} de victoires)"


def build_leaderboard_embed(results: list[PlayerResults], week: Week, title: str) -> discord.Embed:
    embed = discord.Embed(title=title, description=f"Semaine {format_week(week)}", color=COLOR_INFO)
    if not results:
        embed.description += "\n\nAucune partie jouée par les joueurs suivis. 😴"
    else:
        by_games = rank_by_games(results)[:MAX_LINES]
        by_wins = rank_by_wins(results)[:MAX_LINES]
        embed.add_field(
            name="🎮 Le plus de parties",
            value="\n".join(_games_line(i, r) for i, r in enumerate(by_games)),
            inline=False,
        )
        embed.add_field(
            name="🏆 Le plus de victoires",
            value="\n".join(_wins_line(i, r) for i, r in enumerate(by_wins)) or "Aucune victoire… 💀",
            inline=False,
        )
    embed.set_footer(text="Parties classées et normales, hors remakes")
    return embed


def build_awards_embed(lines: list[str]) -> discord.Embed | None:
    """Awards de la semaine, ou None si aucun n'a de gagnant."""
    if not lines:
        return None
    embed = discord.Embed(
        title="🏅  Les Awards de la semaine", description="\n".join(lines), color=COLOR_AWARDS
    )
    embed.set_footer(text="Moyennes à partir de 3 parties, duos à partir de 2 parties ensemble")
    return embed


def build_week_embeds(
    results: list[PlayerResults], games: list[PlayedGame], week: Week, title: str
) -> list[discord.Embed]:
    """Classement de la semaine, suivi des awards s'il y en a."""
    embeds = [build_leaderboard_embed(results, week, title)]
    if awards := build_awards_embed(compute_awards(games)):
        embeds.append(awards)
    return embeds
