"""Journal structuré des commandes et des événements du bot.

Chaque commande exécutée (slash ou « $ ») produit une ligne `CMD {json}`, chaque événement notable
(alerte de partie, récap, rappel d'objectifs) une ligne `EVT {json}`, et chaque minute une ligne `RIOT {json}`
résume l'utilisation de l'API Riot (requêtes, codes, quotas de la clé), sur le logger `botdiff.audit`.
Le moniteur (botdiff-monitor) lit ces lignes dans les logs Docker pour l'historique des commandes.
"""

from __future__ import annotations

import json
import logging
import time
from datetime import UTC, datetime
from typing import Any

logger = logging.getLogger("botdiff.audit")

MAX_VALUE = 100


def _value(v: Any) -> Any:
    if v is None or isinstance(v, bool | int | float):
        return v
    name = getattr(v, "display_name", None) or getattr(v, "name", None)
    if name is not None and hasattr(v, "id"):  # membre, salon, rôle Discord
        return f"{name} ({v.id})"
    return str(v)[:MAX_VALUE]


def command_options(interaction: Any, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    raw = (
        dict(extra) if extra is not None else dict(vars(getattr(interaction, "namespace", None) or object()))
    )
    return {k: _value(v) for k, v in raw.items() if not k.startswith("_")}


def _elapsed_ms(interaction: Any, started: float | None) -> int | None:
    if started is not None:
        return round((time.monotonic() - started) * 1000)
    created = getattr(interaction, "created_at", None)
    if isinstance(created, datetime):
        return max(0, round((datetime.now(UTC) - created).total_seconds() * 1000))
    return None


def log_command(
    interaction: Any,
    command: str,
    *,
    source: str,
    status: str = "ok",
    error: BaseException | str | None = None,
    started: float | None = None,
    options: dict[str, Any] | None = None,
) -> None:
    """status : ok | user_error (erreur montrée à l'utilisateur, ex. joueur inconnu) | error (bug)."""
    guild = getattr(interaction, "guild", None)
    user = getattr(interaction, "user", None)
    payload = {
        "cmd": command,
        "src": source,
        "status": status,
        "ms": _elapsed_ms(interaction, started),
        "guild_id": getattr(interaction, "guild_id", None),
        "guild": getattr(guild, "name", None),
        "user_id": getattr(user, "id", None),
        "user": getattr(user, "display_name", None) or getattr(user, "name", None),
        "options": command_options(interaction, options),
    }
    if error is not None:
        payload["error"] = (error if isinstance(error, str) else f"{type(error).__name__}: {error}")[:300]
    logger.info("CMD %s", json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str))


def log_event(kind: str, **data: Any) -> None:
    payload = {"type": kind, **{k: _value(v) for k, v in data.items()}}
    logger.info("EVT %s", json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str))


def log_riot(payload: dict[str, Any]) -> None:
    """Statistiques d'utilisation de l'API Riot sur la dernière minute (ligne RIOT {json})."""
    logger.info("RIOT %s", json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str))


def command_name(command: Any) -> str:
    return getattr(command, "qualified_name", None) or getattr(command, "name", None) or "?"
