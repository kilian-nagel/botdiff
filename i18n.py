"""Traductions des messages du bot (français / anglais).

La langue des messages est choisie par serveur avec /language (français par défaut).
Les noms et descriptions des commandes slash suivent, eux, la langue du client Discord
de chaque membre : texte de base en anglais, traduit en français par CommandTranslator.
"""

from __future__ import annotations

from datetime import date

import discord
from discord import app_commands

DEFAULT_LANGUAGE = "fr"
LANGUAGES = {"fr": "Français", "en": "English"}

MESSAGES: dict[str, dict[str, str]] = {
    # ── Commandes ──────────────────────────────────────────
    "added": {
        "fr": "✅ **{player}** est maintenant surveillé !",
        "en": "✅ **{player}** is now being tracked!",
    },
    "already_tracked": {
        "fr": "⚠️ **{player}** est déjà dans la liste de surveillance.",
        "en": "⚠️ **{player}** is already being tracked.",
    },
    "removed": {
        "fr": "🗑️ **{player}** a été retiré de la surveillance.",
        "en": "🗑️ **{player}** is no longer being tracked.",
    },
    "not_in_list": {
        "fr": "⚠️ **{player}** n'est pas dans la liste.",
        "en": "⚠️ **{player}** is not in the list.",
    },
    "list_empty": {
        "fr": "📋 Aucun joueur surveillé pour le moment.\nUtilise `/add` pour en ajouter.",
        "en": "📋 No players tracked yet.\nUse `/add` to add one.",
    },
    "list_title": {"fr": "📋  Joueurs surveillés", "en": "📋  Tracked players"},
    "list_footer": {"fr": "{count} joueur(s)", "en": "{count} player(s)"},
    "list_footer_linked": {
        "fr": ", {count} lié(s) à un membre Discord",
        "en": ", {count} linked to a Discord member",
    },
    "linked_to": {"fr": "🔗 Lié à <@{member}>.", "en": "🔗 Linked to <@{member}>."},
    "linked": {
        "fr": "🔗 **{player}** est maintenant lié à <@{member}>.",
        "en": "🔗 **{player}** is now linked to <@{member}>.",
    },
    "unlinked": {
        "fr": "✂️ **{player}** n'est plus lié à <@{member}>.",
        "en": "✂️ **{player}** is no longer linked to <@{member}>.",
    },
    "not_linked": {
        "fr": "**{player}** n'est lié à aucun membre.",
        "en": "**{player}** is not linked to any member.",
    },
    "unlink_forbidden": {
        "fr": (
            "**{player}** est lié à <@{member}> : seul ce membre"
            " ou un membre avec la permission « Gérer le serveur » peut le délier."
        ),
        "en": (
            "**{player}** is linked to <@{member}>: only that member"
            " or a member with the “Manage Server” permission can unlink it."
        ),
    },
    "link_others_forbidden": {
        "fr": "Seuls les membres avec la permission « Gérer le serveur » peuvent lier un compte à quelqu'un d'autre.",
        "en": "Only members with the “Manage Server” permission can link an account to someone else.",
    },
    "already_linked": {
        "fr": "**{player}** est déjà lié à <@{member}>.",
        "en": "**{player}** is already linked to <@{member}>.",
    },
    "not_tracked": {
        "fr": "**{player}** n'est pas suivi sur ce serveur : ajoute-le avec `/add`.",
        "en": "**{player}** is not tracked on this server: add them with `/add`.",
    },
    "leaderboard_current": {"fr": "🏆  Classement de la semaine", "en": "🏆  This week's leaderboard"},
    "leaderboard_last": {
        "fr": "📅  Classement de la semaine dernière",
        "en": "📅  Last week's leaderboard",
    },
    "channel_set": {
        "fr": "📢 Les alertes de fin de partie seront envoyées dans <#{channel}>.",
        "en": "📢 End-of-game alerts will be posted in <#{channel}>.",
    },
    "language_set": {
        "fr": "🌐 Le bot parle maintenant français.",
        "en": "🌐 The bot now speaks English.",
    },
    "game_finished": {
        "fr": "🎮 {names} vient de terminer une partie !",
        "en": "🎮 {names} just finished a game!",
    },
    "tag_unknown": {
        "fr": "**{name}** n'est pas suivi sur ce serveur : précise son tag.",
        "en": "**{name}** is not tracked on this server: please give their tag.",
    },
    "tag_ambiguous": {
        "fr": "Plusieurs joueurs suivis s'appellent **{name}** ({tags}) : précise le tag.",
        "en": "Several tracked players are named **{name}** ({tags}): please give the tag.",
    },
    "no_recent_game": {
        "fr": "Aucune partie récente pour **{player}**.",
        "en": "No recent game for **{player}**.",
    },
    "no_recent_games": {
        "fr": "Aucune partie récente trouvée pour **{player}**.",
        "en": "No recent games found for **{player}**.",
    },
    # ── Erreurs ────────────────────────────────────────────
    "error_not_found": {
        "fr": "❌ Joueur ou partie introuvable. Vérifie le pseudo et le tag.",
        "en": "❌ Player or game not found. Check the name and the tag.",
    },
    "error_api_key": {
        "fr": "❌ La clé API Riot est invalide ou a expiré.",
        "en": "❌ The Riot API key is invalid or has expired.",
    },
    "error_rate_limit": {
        "fr": "❌ Trop de requêtes vers l'API Riot, réessaie dans une minute.",
        "en": "❌ Too many requests to the Riot API, try again in a minute.",
    },
    "error_no_response": {
        "fr": "❌ L'API Riot ne répond pas, réessaie plus tard.",
        "en": "❌ The Riot API is not responding, try again later.",
    },
    "error_unavailable": {
        "fr": "❌ L'API Riot est indisponible pour le moment, réessaie plus tard.",
        "en": "❌ The Riot API is unavailable right now, try again later.",
    },
    "error_internal": {"fr": "❌ Une erreur interne est survenue.", "en": "❌ An internal error occurred."},
    # ── Cartes de partie ───────────────────────────────────
    "victory": {"fr": "Victoire", "en": "Victory"},
    "defeat": {"fr": "Défaite", "en": "Defeat"},
    "damage": {"fr": "{damage} dégâts", "en": "{damage} damage"},
    # ── Profil ─────────────────────────────────────────────
    "profile_no_games": {"fr": "Aucune partie récente trouvée.", "en": "No recent games found."},
    "profile_damage": {"fr": "Dégâts", "en": "Damage"},
    "profile_averages": {"fr": "📊 Moyennes ({count} parties)", "en": "📊 Averages ({count} games)"},
    "profile_champions": {"fr": "👑 Champions favoris", "en": "👑 Favorite champions"},
    # ── Boutons ────────────────────────────────────────────
    "button_profile": {"fr": "Profil", "en": "Profile"},
    "button_details": {"fr": "Détails", "en": "Details"},
    "stalking": {
        "fr": "🕵️‍♂️ **{user}** est en train de stalker en cachette...",
        "en": "🕵️‍♂️ **{user}** is secretly stalking...",
    },
    "calculator": {
        "fr": "🤓 **{user}** sort la calculatrice pour juger qui a fait le moins de dégâts...",
        "en": "🤓 **{user}** pulls out the calculator to see who did the least damage...",
    },
    "team_details": {"fr": "📊 Détails des Équipes", "en": "📊 Team Details"},
    # ── Classement ─────────────────────────────────────────
    "week": {"fr": "Semaine du {start} au {end}", "en": "Week of {start} – {end}"},
    "leaderboard_empty": {
        "fr": "Aucune partie jouée par les joueurs suivis. 😴",
        "en": "No games played by tracked players. 😴",
    },
    "most_games": {"fr": "🎮 Le plus de parties", "en": "🎮 Most games"},
    "most_wins": {"fr": "🏆 Le plus de victoires", "en": "🏆 Most wins"},
    "no_wins": {"fr": "Aucune victoire… 💀", "en": "No wins… 💀"},
    "games_line": {
        "fr": "{place} **{player}** — {games} ({wins}V / {losses}D)",
        "en": "{place} **{player}** — {games} ({wins}W / {losses}L)",
    },
    "wins_line": {
        "fr": "{place} **{player}** — {wins} ({winrate:.0%} de victoires)",
        "en": "{place} **{player}** — {wins} ({winrate:.0%} win rate)",
    },
    "game": {"fr": "partie", "en": "game"},
    "win": {"fr": "victoire", "en": "win"},
    "leaderboard_footer": {
        "fr": "Parties classées et normales, hors remakes",
        "en": "Ranked and normal games, remakes excluded",
    },
    # ── Awards de la semaine ───────────────────────────────
    "awards_title": {"fr": "🏅  Les Awards de la semaine", "en": "🏅  Awards of the week"},
    "awards_footer": {
        "fr": "Moyennes à partir de {average} parties, duos à partir de {duo} parties ensemble",
        "en": "Averages from {average} games, duos from {duo} games together",
    },
    "award_climber": {
        "fr": "📈 **Plus gros grimpeur** : {name} ({lp})",
        "en": "📈 **Biggest climber**: {name} ({lp})",
    },
    "award_faller": {
        "fr": "📉 **Plus grosse chute** : {name} ({lp})",
        "en": "📉 **Biggest fall**: {name} ({lp})",
    },
    "award_best_duo": {
        "fr": "🤝 **Meilleur duo** : {names} ({wins}V / {losses}D ensemble)",
        "en": "🤝 **Best duo**: {names} ({wins}W / {losses}L together)",
    },
    "award_cursed_duo": {
        "fr": "💔 **Duo maudit** : {names} ({wins}V / {losses}D ensemble)",
        "en": "💔 **Cursed duo**: {names} ({wins}W / {losses}L together)",
    },
    "award_kda": {
        "fr": "🎯 **Meilleur KDA** : {name} ({kda:.2f} KDA sur {games} parties)",
        "en": "🎯 **Best KDA**: {name} ({kda:.2f} KDA over {games} games)",
    },
    "award_deaths": {
        "fr": "💀 **Le plus de morts** : {name} ({deaths} morts en {games} parties)",
        "en": "💀 **Most deaths**: {name} ({deaths} deaths in {games} games)",
    },
    "award_vision": {
        "fr": "🙈 **Pire vision** : {name} ({vision:.1f} de vision par partie)",
        "en": "🙈 **Worst vision**: {name} ({vision:.1f} vision per game)",
    },
    "award_spam": {
        "fr": "🔁 **Champion le plus spammé** : {name} ({games} parties sur {champion})",
        "en": "🔁 **Most spammed champion**: {name} ({games} games on {champion})",
    },
    # ── Rangs et tilt ──────────────────────────────────────
    "tier_up": {
        "fr": "🏆 {name} vient de **MONTER de division** ! {old} ➔ **{new}** 🎉",
        "en": "🏆 {name} just **MOVED UP a tier**! {old} ➔ **{new}** 🎉",
    },
    "rank_up": {
        "fr": "📈 {name} a rank up ! ({old} ➔ **{new}**)",
        "en": "📈 {name} ranked up! ({old} ➔ **{new}**)",
    },
    "tier_down": {
        "fr": (
            "💀 {name} vient de **DESCENDRE de division**... "
            "Décidément, LoL c'est pas fait pour tout le monde 🥶 Bienvenue en **{new}** !"
        ),
        "en": (
            "💀 {name} just **DROPPED a tier**... LoL clearly isn't for everyone 🥶 Welcome to **{new}**!"
        ),
    },
    "rank_down": {
        "fr": (
            "📉 {name} a rank down !\n"
            "Décidément, LoL c'est pas fait pour tout le monde 🥶... Bienvenue en **{new}** !"
        ),
        "en": "📉 {name} ranked down!\nLoL clearly isn't for everyone 🥶... Welcome to **{new}**!",
    },
    "tilt": {
        "fr": (
            "🚨 **Alerte tilt** : **{player}** enchaîne {count} défaites d'affilée, "
            "quelqu'un lui prend son clavier ⌨️🔥"
        ),
        "en": (
            "🚨 **Tilt alert**: **{player}** has lost {count} games in a row, "
            "someone take their keyboard away ⌨️🔥"
        ),
    },
    # ── Files de jeu ───────────────────────────────────────
    "queue_420": {"fr": "Classée Solo/Duo", "en": "Ranked Solo/Duo"},
    "queue_440": {"fr": "Classée Flex", "en": "Ranked Flex"},
}

MONTHS = {
    "fr": (
        "janvier", "février", "mars", "avril", "mai", "juin",
        "juillet", "août", "septembre", "octobre", "novembre", "décembre",
    ),
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
}  # fmt: skip


def t(lang: str, key: str, **kwargs: object) -> str:
    """Message `key` dans la langue `lang` (français si la langue ou la traduction manque)."""
    texts = MESSAGES[key]
    return texts.get(lang, texts[DEFAULT_LANGUAGE]).format(**kwargs)


def has(key: str) -> bool:
    return key in MESSAGES


def plural(lang: str, count: int, key: str) -> str:
    """« 3 parties » / « 3 games »."""
    word = t(lang, key)
    return f"{count} {word}{'s' if count > 1 else ''}"


def format_day(lang: str, d: date) -> str:
    month = MONTHS.get(lang, MONTHS[DEFAULT_LANGUAGE])[d.month - 1]
    return f"{month} {d.day}" if lang == "en" else f"{d.day} {month}"


# ── Commandes slash : textes de base en anglais, traduits pour les clients en français ──
COMMAND_TEXTS_FR = {
    "Track a LoL player.": "Ajouter un joueur LoL à la surveillance.",
    "Stop tracking a player.": "Retirer un joueur de la surveillance.",
    "Show the tracked players.": "Afficher la liste des joueurs surveillés.",
    "This week's leaderboard: who played and won the most games.": (
        "Classement de la semaine : qui a joué et gagné le plus de parties."
    ),
    "week": "semaine",
    "Week to show (current week by default)": "Semaine à afficher (par défaut, la semaine en cours)",
    "This week": "Cette semaine",
    "Last week": "Semaine dernière",
    "Use this channel for end-of-game alerts.": "Définir ce salon comme canal d'alertes de fin de partie.",
    "Simulate an end-of-game alert (to check how it looks).": (
        "Simuler une alerte de fin de partie (pour tester le rendu)."
    ),
    "Show a player's last 5 games.": "Afficher les 5 dernières parties d'un joueur.",
    "Show a player's full profile and stats.": "Afficher le profil complet et les statistiques d'un joueur.",
    "Change the bot's language on this server.": "Changer la langue du bot sur ce serveur.",
    "Link a tracked LoL account to a Discord member.": "Lier un compte LoL suivi à un membre Discord.",
    "Unlink a tracked LoL account from its Discord member.": "Délier un compte LoL suivi de son membre Discord.",
    "member": "membre",
    "Discord member to link (defaults to you)": "Membre Discord à lier (par défaut, toi)",
    "Discord member to link (optional)": "Membre Discord à lier (facultatif)",
    "language": "langue",
    "Language of the bot's messages": "Langue des messages du bot",
    "Riot name of the player (e.g. Faker)": "Nom Riot du joueur (ex : Faker)",
    "Tagline (e.g. T1)": "Tagline (ex : T1)",
    "Tagline (optional if the name is tracked and unique on the server)": (
        "Tagline (facultatif si le pseudo est suivi et unique sur le serveur)"
    ),
}

FRENCH_LOCALES = {discord.Locale.french}


class CommandTranslator(app_commands.Translator):
    async def translate(
        self,
        string: app_commands.locale_str,
        locale: discord.Locale,
        context: app_commands.TranslationContextTypes,
    ) -> str | None:
        if locale in FRENCH_LOCALES:
            return COMMAND_TEXTS_FR.get(string.message)
        return None
