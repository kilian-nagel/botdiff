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


RECEIVED = "botdiff_received"  # instant (monotonic) où le bot a reçu la commande
DISCORD_MS = "botdiff_discord_ms"  # délai entre le clic (côté Discord) et la réception par le bot


def mark_received(interaction: Any) -> None:
    """À appeler dès la réception d'une commande : sépare le délai Discord du temps de traitement du bot."""
    extras = getattr(interaction, "extras", None)
    if not isinstance(extras, dict) or RECEIVED in extras:
        return
    extras[RECEIVED] = time.monotonic()
    created = getattr(interaction, "created_at", None)
    if isinstance(created, datetime):
        extras[DISCORD_MS] = max(0, round((datetime.now(UTC) - created).total_seconds() * 1000))


def _timings(interaction: Any, started: float | None) -> dict[str, int | None]:
    """ms : durée totale vue par l'utilisateur quand on la connaît (sinon le traitement) ;
    bot_ms : traitement par le bot, réponse comprise ; discord_ms : délai avant réception."""
    extras = getattr(interaction, "extras", None)
    extras = extras if isinstance(extras, dict) else {}
    received = started if started is not None else extras.get(RECEIVED)
    bot_ms = round((time.monotonic() - received) * 1000) if received is not None else None
    discord_ms = extras.get(DISCORD_MS)
    created = getattr(interaction, "created_at", None)
    if isinstance(created, datetime):
        total = max(0, round((datetime.now(UTC) - created).total_seconds() * 1000))
    else:
        total = bot_ms
    return {"ms": total, "bot_ms": bot_ms, "discord_ms": discord_ms}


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
        **_timings(interaction, started),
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
