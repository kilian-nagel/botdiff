"""Classement hebdomadaire : bornes de la semaine et tri des joueurs."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from database import PlayerResults
from models import Match

# Fuseau des semaines (lundi 0 h → lundi suivant 0 h) et de l'heure du récap.
TIMEZONE = ZoneInfo(os.getenv("BOTDIFF_TIMEZONE", "Europe/Paris"))

# Files comptées : classées (Solo/Duo, Flex) et normales (Draft, Blind, Quickplay, Swiftplay).
COUNTED_QUEUES = frozenset({420, 440, 400, 430, 480, 490})


def counts_for_leaderboard(match: Match) -> bool:
    return match.queue_id in COUNTED_QUEUES


@dataclass(frozen=True)
class Week:
    monday: date

    @classmethod
    def containing(cls, moment: datetime, weeks_ago: int = 0) -> Week:
        local = moment.astimezone(TIMEZONE).date()
        return cls(local - timedelta(days=local.weekday(), weeks=weeks_ago))

    @property
    def start(self) -> int:
        """Lundi 0 h, en secondes Unix."""
        return int(datetime.combine(self.monday, time(0), TIMEZONE).timestamp())

    @property
    def end(self) -> int:
        """Lundi suivant 0 h (exclu), en secondes Unix."""
        return int(datetime.combine(self.monday + timedelta(days=7), time(0), TIMEZONE).timestamp())

    @property
    def sunday(self) -> date:
        return self.monday + timedelta(days=6)


def rank_by_games(results: list[PlayerResults]) -> list[PlayerResults]:
    """Le plus de parties ; à égalité, le plus de victoires."""
    return sorted(results, key=lambda r: (-r.games, -r.wins, r.ref.display.lower()))


def rank_by_wins(results: list[PlayerResults]) -> list[PlayerResults]:
    """Le plus de victoires ; à égalité, le meilleur taux de victoire."""
    return sorted((r for r in results if r.wins), key=lambda r: (-r.wins, -r.winrate, r.ref.display.lower()))
