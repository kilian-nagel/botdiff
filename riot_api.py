"""Client asynchrone pour l'API Riot Games.

Respecte les limites de débit de la clé (fenêtres glissantes) et gère les
réponses 429 en attendant le délai du header Retry-After.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections import OrderedDict, deque
from typing import Any
from urllib.parse import quote

import aiohttp

from models import Match

logger = logging.getLogger("botdiff.riot_api")

ACCOUNT_V1_URL = (
    "https://{region}.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
)
ACCOUNT_V1_PUUID_URL = "https://{region}.api.riotgames.com/riot/account/v1/accounts/by-puuid/{puuid}"
SUMMONER_V4_URL = "https://{platform}.api.riotgames.com/lol/summoner/v4/summoners/by-puuid/{puuid}"
LEAGUE_V4_PUUID_URL = "https://{platform}.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"
MATCH_V5_IDS_URL = "https://{region}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"
MATCH_V5_DETAIL_URL = "https://{region}.api.riotgames.com/lol/match/v5/matches/{match_id}"

# Limites d'une clé de développement : 20 requêtes / 1 s et 100 requêtes / 2 min.
DEFAULT_RATE_LIMITS: list[tuple[int, float]] = [(20, 1.0), (100, 120.0)]

# Serveur de jeu (platform) → région de routage de Match-V5.
PLATFORM_REGIONS = {
    "euw1": "europe", "eun1": "europe", "tr1": "europe", "ru": "europe", "me1": "europe",
    "na1": "americas", "br1": "americas", "la1": "americas", "la2": "americas",
    "kr": "asia", "jp1": "asia",
    "oc1": "sea", "ph2": "sea", "sg2": "sea", "th2": "sea", "tw2": "sea", "vn2": "sea",
}  # fmt: skip
# Account-V1 n'existe pas sur "sea" : on passe par "asia".
ACCOUNT_REGIONS = {"sea": "asia"}


def region_for_platform(platform: str) -> str:
    """Région de routage correspondant à un serveur de jeu (ex : euw1 → europe)."""
    try:
        return PLATFORM_REGIONS[platform.lower()]
    except KeyError:
        known = ", ".join(sorted(PLATFORM_REGIONS))
        raise ValueError(f"Serveur inconnu : {platform!r} (valeurs possibles : {known})") from None


_RETRY = object()  # sentinelle interne : la requête doit être retentée


class RiotAPIError(Exception):
    """Erreur renvoyée par l'API Riot (status 0 = erreur réseau)."""

    def __init__(self, status: int, message: str) -> None:
        self.status = status
        super().__init__(f"Riot API {status}: {message}")


def parse_rate_limits(spec: str) -> list[tuple[int, float]]:
    """Parse "20:1,100:120" en [(20, 1.0), (100, 120.0)]."""
    limits = []
    for part in spec.split(","):
        count, window = part.strip().split(":")
        limits.append((int(count), float(window)))
    return limits


class RateLimiter:
    """Limiteur à fenêtres glissantes : attend tant qu'une limite est atteinte."""

    def __init__(self, limits: list[tuple[int, float]]) -> None:
        self.limits = limits
        self._calls: deque[float] = deque()
        self._lock = asyncio.Lock()
        self._max_window = max((w for _, w in limits), default=0.0)

    async def acquire(self) -> None:
        async with self._lock:
            while True:
                now = time.monotonic()
                while self._calls and now - self._calls[0] >= self._max_window:
                    self._calls.popleft()
                wait = 0.0
                for limit, window in self.limits:
                    recent = [t for t in self._calls if now - t < window]
                    if len(recent) >= limit:
                        # On attend que le plus ancien des `limit` derniers appels sorte de la fenêtre.
                        wait = max(wait, recent[-limit] + window - now)
                if wait <= 0:
                    self._calls.append(now)
                    return
                logger.debug("Limite de débit atteinte, pause de %.2fs", wait)
                await asyncio.sleep(wait)


class RiotAPI:
    """Client asynchrone vers l'API Riot Games."""

    MAX_RETRIES = 3
    TIMEOUT = aiohttp.ClientTimeout(total=15)
    # Une partie terminée ne change plus : on garde les plus récentes en mémoire.
    MATCH_CACHE_SIZE = 512

    def __init__(
        self,
        api_key: str,
        region: str = "europe",
        rate_limits: list[tuple[int, float]] | None = None,
    ) -> None:
        self.api_key = api_key
        self.region = region
        self.account_region = ACCOUNT_REGIONS.get(region, region)
        self.limiter = RateLimiter(DEFAULT_RATE_LIMITS if rate_limits is None else rate_limits)
        self._session: aiohttp.ClientSession | None = None
        self._match_cache: OrderedDict[str, Match] = OrderedDict()
        self._match_pending: dict[str, asyncio.Future[Match]] = {}

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=self.TIMEOUT)
        return self._session

    async def close(self) -> None:
        if self._session and not self._session.closed:
            await self._session.close()

    # ── Requête générique ───────────────────────────────────
    async def _request(self, url: str, params: dict[str, Any] | None = None) -> Any:
        session = await self._get_session()
        headers = {"X-Riot-Token": self.api_key}

        for attempt in range(1, self.MAX_RETRIES + 1):
            await self.limiter.acquire()
            try:
                result = await self._get_once(session, url, headers, params, attempt)
            except (TimeoutError, aiohttp.ClientError) as exc:
                raise RiotAPIError(0, f"Erreur réseau : {exc!r}") from exc
            if result is not _RETRY:
                return result

        raise RiotAPIError(429, "Rate-limit toujours actif après plusieurs tentatives.")

    async def _get_once(
        self,
        session: aiohttp.ClientSession,
        url: str,
        headers: dict[str, str],
        params: dict[str, Any] | None,
        attempt: int,
    ) -> Any:
        async with session.get(url, headers=headers, params=params) as resp:
            if resp.status == 200:
                return await resp.json()
            if resp.status == 429:
                retry_after = int(resp.headers.get("Retry-After", 5))
                logger.warning(
                    "Rate-limité par Riot (429). Pause de %ds (tentative %d/%d)",
                    retry_after,
                    attempt,
                    self.MAX_RETRIES,
                )
                await asyncio.sleep(retry_after)
                return _RETRY
            raise RiotAPIError(resp.status, await resp.text())

    # ── Account-V1 ──────────────────────────────────────────
    async def get_puuid(self, game_name: str, tag_line: str) -> str:
        url = ACCOUNT_V1_URL.format(
            region=self.account_region,
            game_name=quote(game_name, safe=""),
            tag_line=quote(tag_line, safe=""),
        )
        data = await self._request(url)
        return data["puuid"]

    async def get_account_by_puuid(self, puuid: str) -> dict[str, Any]:
        url = ACCOUNT_V1_PUUID_URL.format(region=self.account_region, puuid=puuid)
        return await self._request(url)

    # ── Match-V5 ────────────────────────────────────────────
    async def get_match_ids(
        self, puuid: str, count: int = 5, start: int = 0, queue: int | None = None
    ) -> list[str]:
        url = MATCH_V5_IDS_URL.format(region=self.region, puuid=puuid)
        params: dict[str, Any] = {"start": start, "count": count}
        if queue is not None:
            params["queue"] = queue
        return await self._request(url, params=params)

    async def get_match_detail(self, match_id: str) -> dict[str, Any]:
        url = MATCH_V5_DETAIL_URL.format(region=self.region, match_id=match_id)
        return await self._request(url)

    async def get_match(self, match_id: str) -> Match:
        """Détail d'une partie, depuis le cache si possible.

        Les demandes simultanées d'une même partie partagent une seule requête ;
        les erreurs ne sont pas mises en cache.
        """
        if (match := self._match_cache.get(match_id)) is not None:
            self._match_cache.move_to_end(match_id)
            return match
        pending = self._match_pending.get(match_id)
        if pending is None:
            pending = asyncio.ensure_future(self._fetch_match(match_id))
            self._match_pending[match_id] = pending
        return await asyncio.shield(pending)

    async def _fetch_match(self, match_id: str) -> Match:
        try:
            match = Match.from_api(await self.get_match_detail(match_id))
        finally:
            self._match_pending.pop(match_id, None)
        self._match_cache[match_id] = match
        if len(self._match_cache) > self.MATCH_CACHE_SIZE:
            self._match_cache.popitem(last=False)
        return match

    async def get_recent_matches(self, puuid: str, count: int) -> list[Match]:
        """Les `count` dernières parties d'un joueur (celles en erreur sont ignorées)."""
        match_ids = await self.get_match_ids(puuid, count=count)
        results = await asyncio.gather(*(self.get_match(mid) for mid in match_ids), return_exceptions=True)
        matches = []
        for mid, res in zip(match_ids, results, strict=True):
            if isinstance(res, BaseException):
                logger.warning("Impossible de récupérer le match %s : %s", mid, res)
            else:
                matches.append(res)
        return matches

    # ── Summoner-V4 / League-V4 ─────────────────────────────
    async def get_summoner_by_puuid(self, platform: str, puuid: str) -> dict[str, Any]:
        url = SUMMONER_V4_URL.format(platform=platform, puuid=puuid)
        return await self._request(url)

    async def get_league_entries_by_puuid(self, platform: str, puuid: str) -> list[dict[str, Any]]:
        url = LEAGUE_V4_PUUID_URL.format(platform=platform, puuid=puuid)
        return await self._request(url)
