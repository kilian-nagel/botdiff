"""Classement hebdomadaire : bornes de la semaine, tri des joueurs et awards."""

from __future__ import annotations

import os
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from itertools import combinations
from zoneinfo import ZoneInfo

from database import PlayedGame, PlayerResults
from i18n import DEFAULT_LANGUAGE, t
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


# ── Awards de la semaine ────────────────────────────────────
# Parties minimum pour les moyennes (KDA, vision) et les duos, pour éviter les coups de chance.
MIN_GAMES_AVERAGE = 3
MIN_GAMES_DUO = 2
MIN_GAMES_CHAMPION = 3


@dataclass
class _PlayerWeek:
    name: str
    games: int = 0
    kills: int = 0
    deaths: int = 0
    assists: int = 0
    vision: int = 0
    lp: int | None = None
    champions: Counter[str] = field(default_factory=Counter)

    @property
    def kda(self) -> float:
        return (self.kills + self.assists) / max(self.deaths, 1)


def _signed_lp(lp: int) -> str:
    return f"+{lp} LP" if lp >= 0 else f"−{-lp} LP"


def _player_weeks(games: list[PlayedGame]) -> list[_PlayerWeek]:
    weeks: dict[str, _PlayerWeek] = {}
    for g in games:
        w = weeks.setdefault(g.puuid, _PlayerWeek(f"**{g.ref.display}**"))
        if g.lp_delta is not None:
            w.lp = (w.lp or 0) + g.lp_delta
        if not g.has_stats:
            continue
        w.games += 1
        w.kills += g.kills or 0
        w.deaths += g.deaths or 0
        w.assists += g.assists or 0
        w.vision += g.vision or 0
        w.champions[g.champion or "?"] += 1
    return sorted(weeks.values(), key=lambda w: w.name.lower())


def _duo_records(games: list[PlayedGame]) -> list[tuple[str, int, int]]:
    """(noms, victoires, défaites) de chaque paire de joueurs suivis dans la même équipe."""
    by_match: dict[str, list[PlayedGame]] = defaultdict(list)
    for g in games:
        if g.team_id is not None:
            by_match[g.match_id].append(g)
    records: dict[tuple[str, str], list[int]] = {}
    names: dict[tuple[str, str], str] = {}
    for match_games in by_match.values():
        for a, b in combinations(sorted(match_games, key=lambda g: g.ref.display.lower()), 2):
            if a.team_id != b.team_id:
                continue
            key = (a.puuid, b.puuid)
            names[key] = f"**{a.ref.display}** & **{b.ref.display}**"
            record = records.setdefault(key, [0, 0])
            record[0 if a.win else 1] += 1
    return sorted(
        ((names[k], w, lo) for k, (w, lo) in records.items() if w + lo >= MIN_GAMES_DUO),
        key=lambda r: r[0].lower(),
    )


def compute_awards(games: list[PlayedGame], lang: str = DEFAULT_LANGUAGE) -> list[str]:
    """Lignes des awards de la semaine ; une catégorie sans candidat est omise."""
    lines: list[str] = []
    players = _player_weeks(games)

    lp_moves = [(p.lp, p.name) for p in players if p.lp is not None]
    if lp_moves:
        lp, name = max(lp_moves, key=lambda m: m[0])
        if lp > 0:
            lines.append(t(lang, "award_climber", name=name, lp=_signed_lp(lp)))
        lp, name = min(lp_moves, key=lambda m: m[0])
        if lp < 0:
            lines.append(t(lang, "award_faller", name=name, lp=_signed_lp(lp)))

    duos = _duo_records(games)
    best_duo = max((d for d in duos if d[1]), key=lambda d: (d[1], d[1] / (d[1] + d[2])), default=None)
    if best_duo:
        lines.append(t(lang, "award_best_duo", names=best_duo[0], wins=best_duo[1], losses=best_duo[2]))
    cursed = [d for d in duos if d[2] > d[1] and d != best_duo]
    if cursed:
        duo = max(cursed, key=lambda d: (d[2], d[2] / (d[1] + d[2])))
        lines.append(t(lang, "award_cursed_duo", names=duo[0], wins=duo[1], losses=duo[2]))

    regulars = [p for p in players if p.games >= MIN_GAMES_AVERAGE]
    if regulars:
        p = max(regulars, key=lambda p: p.kda)
        lines.append(t(lang, "award_kda", name=p.name, kda=p.kda, games=p.games))
    feeders = [p for p in players if p.deaths]
    if feeders:
        p = max(feeders, key=lambda p: p.deaths)
        lines.append(t(lang, "award_deaths", name=p.name, deaths=p.deaths, games=p.games))
    if regulars:
        p = min(regulars, key=lambda p: p.vision / p.games)
        lines.append(t(lang, "award_vision", name=p.name, vision=p.vision / p.games))

    spams = [(p, *p.champions.most_common(1)[0]) for p in players if p.champions]
    spams = [spam for spam in spams if spam[2] >= MIN_GAMES_CHAMPION]
    if spams:
        p, champion, count = max(spams, key=lambda s: s[2])
        lines.append(t(lang, "award_spam", name=p.name, games=count, champion=champion))
    return lines
