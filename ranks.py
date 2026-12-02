"""Comparaison des rangs et messages de montée / descente."""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Any

from models import PlayerRef

TIER_ORDER = {
    "IRON": 0,
    "BRONZE": 1,
    "SILVER": 2,
    "GOLD": 3,
    "PLATINUM": 4,
    "EMERALD": 5,
    "DIAMOND": 6,
    "MASTER": 7,
    "GRANDMASTER": 8,
    "CHALLENGER": 9,
}
DIVISION_ORDER = {"IV": 0, "III": 1, "II": 2, "I": 3}


def rank_value(tier: str, division: str) -> int:
    return TIER_ORDER.get(tier.upper(), 0) * 10 + DIVISION_ORDER.get(division, 0)


def find_solo_queue(entries: list[dict[str, Any]]) -> dict[str, Any] | None:
    return next((e for e in entries if e.get("queueType") == "RANKED_SOLO_5x5"), None)


@dataclass(frozen=True)
class Rank:
    tier: str
    division: str

    @property
    def label(self) -> str:
        return f"{self.tier.title()} {self.division}"


@dataclass(frozen=True)
class RankChange:
    player: PlayerRef
    old: Rank
    new: Rank

    @property
    def promoted(self) -> bool:
        return rank_value(self.new.tier, self.new.division) > rank_value(self.old.tier, self.old.division)

    @property
    def tier_changed(self) -> bool:
        return self.old.tier.upper() != self.new.tier.upper()

    def message(self) -> str:
        name = f"**{self.player.display}**"
        if self.promoted and self.tier_changed:
            return f"🏆 {name} vient de **MONTER de division** ! {self.old.label} ➔ **{self.new.label}** 🎉"
        if self.promoted:
            return f"📈 {name} a rank up ! ({self.old.label} ➔ **{self.new.label}**)"
        if self.tier_changed:
            return (
                f"💀 {name} vient de **DESCENDRE de division**... "
                f"Décidément, LoL c'est pas fait pour tout le monde 🥶 "
                f"Bienvenue en **{self.new.label}** !"
            )
        return (
            f"📉 {name} a rank down !\n"
            f"Décidément, LoL c'est pas fait pour tout le monde 🥶... "
            f"Bienvenue en **{self.new.label}** !"
        )

    def banner(self) -> io.BytesIO | None:
        """Bannière image, uniquement pour un changement de tier."""
        if not self.tier_changed:
            return None
        from embeds.images import build_rank_change_image

        return build_rank_change_image(self.old, self.new, promoted=self.promoted)


def detect_rank_change(player: PlayerRef, old: Rank | None, new: Rank) -> RankChange | None:
    if old is None:
        return None
    if rank_value(old.tier, old.division) == rank_value(new.tier, new.division):
        return None
    return RankChange(player, old, new)
