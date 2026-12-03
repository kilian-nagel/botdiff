"""Traductions des messages du bot (français / anglais).

La langue des messages est choisie par serveur avec /language (français par défaut).
Les noms et descriptions des commandes slash suivent, eux, la langue du client Discord
de chaque membre : texte de base en anglais, traduit en français par CommandTranslator.
"""

from __future__ import annotations

import random
from collections import defaultdict, deque
from collections.abc import Hashable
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
    "no_linked_account": {
        "fr": "Aucun compte n'est lié à toi sur ce serveur : précise un pseudo, ou lie ton compte avec `/link`.",
        "en": "No account is linked to you on this server: give a name, or link your account with `/link`.",
    },
    "several_linked_accounts": {
        "fr": "Plusieurs comptes sont liés à toi ({players}) : précise le pseudo.",
        "en": "Several accounts are linked to you ({players}): give the name.",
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
    # ── Commandes préfixées ($list…) ───────────────────────
    "prefix_usage": {"fr": "Utilisation : `{usage}`", "en": "Usage: `{usage}`"},
    "prefix_usage_group": {"fr": "Utilisation : {usage}", "en": "Usage: {usage}"},
    "prefix_forbidden": {
        "fr": "❌ Il faut la permission « Gérer le serveur » pour cette commande.",
        "en": "❌ This command needs the “Manage Server” permission.",
    },
    "prefix_bad_choice": {
        "fr": "❌ Valeur invalide pour `{param}` : choisis parmi {choices}.",
        "en": "❌ Invalid value for `{param}`: pick one of {choices}.",
    },
    "prefix_bad_member": {
        "fr": "❌ Membre introuvable : {member}. Mentionne-le avec @.",
        "en": "❌ Member not found: {member}. Mention them with @.",
    },
    "prefix_bad_value": {"fr": "❌ Valeur invalide pour `{param}`.", "en": "❌ Invalid value for `{param}`."},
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
    # ── Objectifs de rang ──────────────────────────────────
    "unranked": {"fr": "Non classé", "en": "Unranked"},
    "goal_win": {"fr": "victoire", "en": "win"},
    "goal_need_link": {
        "fr": "Pour fixer un objectif, lie d'abord ton compte LoL avec `/link` 🔗",
        "en": "To set a goal, first link your LoL account with `/link` 🔗",
    },
    "goal_account_not_linked": {
        "fr": "**{player}** n'est lié à aucun membre : lie-le d'abord avec `/link`.",
        "en": "**{player}** is not linked to any member: link it first with `/link`.",
    },
    "goal_forbidden": {
        "fr": (
            "L'objectif de **{player}** appartient à <@{member}> : seul ce membre"
            " ou un membre avec la permission « Gérer le serveur » peut le modifier."
        ),
        "en": (
            "**{player}**'s goal belongs to <@{member}>: only that member"
            " or a member with the Manage Server permission can change it."
        ),
    },
    "goal_already_there": {
        "fr": "**{player}** est déjà **{current}** : vise plus haut que {target} 😏",
        "en": "**{player}** is already **{current}**: aim higher than {target} 😏",
    },
    "goal_rank_missing": {
        "fr": "Précise le rang visé avec l'option `rank` (ex : `/goal action:Fixer mon objectif rank:Gold`).",
        "en": "Give the rank you're aiming for with the `rank` option (e.g. `/goal action:Set my goal rank:Gold`).",
    },
    "goal_bad_date": {
        "fr": "Date invalide : utilise le format JJ/MM/AAAA (ex : 31/12/2026).",
        "en": "Invalid date: use the DD/MM/YYYY format (e.g. 31/12/2026).",
    },
    "goal_past_date": {
        "fr": "La date limite doit être aujourd'hui ou plus tard.",
        "en": "The deadline must be today or later.",
    },
    "goal_set": {
        "fr": "🎯 Objectif fixé pour **{player}** : **{target}**{deadline}.\nDépart : {start}. Point quotidien à 19 h !",
        "en": "🎯 Goal set for **{player}**: **{target}**{deadline}.\nStarting from: {start}. Daily check at 7 pm!",
    },
    "goal_set_deadline": {"fr": " avant le {date}", "en": " by {date}"},
    "goal_none": {
        "fr": "**{player}** n'a pas d'objectif en cours. Fixe-en un avec `/goal set`.",
        "en": "**{player}** has no goal yet. Set one with `/goal set`.",
    },
    "goal_none_self": {
        "fr": "Tu n'as aucun objectif en cours. Fixe-en un avec `/goal set` 🎯",
        "en": "You have no goal yet. Set one with `/goal set` 🎯",
    },
    "goals_empty": {
        "fr": "🎯 Aucun objectif sur ce serveur pour l'instant. Lance-toi avec `/goal set` !",
        "en": "🎯 No goals on this server yet. Get started with `/goal set`!",
    },
    "goal_removed": {
        "fr": "🏳️ **{player}** abandonne son objectif **{target}**. On ne dira rien… ou presque.",
        "en": "🏳️ **{player}** gives up on **{target}**. We won't say a word… almost.",
    },
    "goals_title": {"fr": "🎯  Objectifs du serveur", "en": "🎯  Server goals"},
    "goal_reminder_title": {"fr": "🎯  Point objectifs du jour", "en": "🎯  Daily goal check"},
    "goal_footer": {
        "fr": "Estimation : ~{lp} LP par victoire  •  Solo/Duo uniquement",
        "en": "Estimate: ~{lp} LP per win  •  Solo/Duo only",
    },
    # États (rappels et /goals)
    "goal_state_reached": {"fr": "✅ Objectif atteint !", "en": "✅ Goal reached!"},
    "goal_delta_up": {"fr": "📈 +{lp} LP depuis hier", "en": "📈 +{lp} LP since yesterday"},
    "goal_delta_down": {"fr": "📉 −{lp} LP depuis hier", "en": "📉 −{lp} LP since yesterday"},
    "goal_delta_none": {"fr": "➖ 0 LP depuis hier", "en": "➖ 0 LP since yesterday"},
    "goal_deadline_today": {"fr": "⏰ Dernier jour !", "en": "⏰ Last day!"},
    "goal_deadline_soon": {"fr": "⏰ J-{days}", "en": "⏰ {days} days left"},
    "goal_deadline_date": {"fr": "📅 avant le {date}", "en": "📅 by {date}"},
    "goal_achieved_on": {"fr": "le {date}", "en": "on {date}"},
    # Alertes immédiates (après une classée)
    # ── Récap de session ───────────────────────────────────
    "session_title": {"fr": "🌙  Fin de session pour {player}", "en": "🌙  Session over for {player}"},
    "session_record": {
        "fr": "📊 **{games}** · {wins}V / {losses}D ({winrate} %)",
        "en": "📊 **{games}** · {wins}W / {losses}L ({winrate}%)",
    },
    "session_lp_up": {"fr": "📈 **+{lp} LP** sur la session", "en": "📈 **+{lp} LP** this session"},
    "session_lp_down": {"fr": "📉 **−{lp} LP** sur la session", "en": "📉 **−{lp} LP** this session"},
    "session_playtime": {"fr": "⏱️ {time} de jeu", "en": "⏱️ {time} of play"},
    "session_champion": {
        "fr": "🎭 Champion le plus joué : **{champion}** ({wins}V / {losses}D)",
        "en": "🎭 Most played: **{champion}** ({wins}W / {losses}L)",
    },
    # ── Files de jeu ───────────────────────────────────────
    "queue_420": {"fr": "Classée Solo/Duo", "en": "Ranked Solo/Duo"},
    "queue_440": {"fr": "Classée Flex", "en": "Ranked Flex"},
}


# ── Variantes : plusieurs formulations, pour ne pas lire la même phrase chaque jour ──
# Chaque variante n'utilise que des paramètres présents dans la première.
MESSAGE_VARIANTS: dict[str, dict[str, tuple[str, ...]]] = {
    # Réaction à /goal set, de plus en plus moqueuse avec la distance (voir goals.set_comment_key).
    "goal_set_easy": {
        "fr": (
            "😏 {target} à ~{wins} ? C'est pas un objectif, c'est une formalité.",
            "😴 ~{wins} pour {target}… tu pouvais viser un peu plus haut, non ?",
            "🥱 {target}, c'est à deux pas. Objectif validé avant le goûter.",
            "😌 Objectif {target} : on appelle ça s'échauffer.",
            "🍼 ~{wins} pour {target}. On ne crie pas victoire trop tôt… mais presque.",
        ),
        "en": (
            "😏 {target} in ~{wins}? That's not a goal, that's a formality.",
            "😴 ~{wins} for {target}… you could have aimed a bit higher, right?",
            "🥱 {target} is right there. Done before snack time.",
            "😌 {target} as a goal: we call that a warm-up.",
            "🍼 ~{wins} for {target}. Let's not celebrate too early… but almost.",
        ),
    },
    "goal_set_reasonable": {
        "fr": (
            "👍 {target}, ~{wins} : objectif raisonnable, on valide.",
            "💪 ~{wins} jusqu'à {target}. Faisable, à condition de ne pas tilter.",
            "🎯 {target} : un vrai objectif, ni trop facile ni trop fou.",
            "👌 Objectif propre : {target} en ~{wins}. Au boulot.",
            "📋 {target} noté. ~{wins}, quelques soirées et c'est réglé.",
        ),
        "en": (
            "👍 {target}, ~{wins}: a reasonable goal, approved.",
            "💪 ~{wins} to {target}. Doable, as long as you don't tilt.",
            "🎯 {target}: a real goal, not too easy, not too crazy.",
            "👌 Clean goal: {target} in ~{wins}. Get to work.",
            "📋 {target} noted. ~{wins}, a few evenings and it's done.",
        ),
    },
    "goal_set_ambitious": {
        "fr": (
            "🔥 {target} ? Ambitieux. ~{wins}, faudra s'accrocher.",
            "😤 ~{wins} pour {target}. On aime l'ambition.",
            "🧗 {target}, ça grimpe. Prévois du café et des nerfs solides.",
            "🚀 {target} en ligne de mire : ~{wins}. Ça va demander du sérieux.",
            "💼 ~{wins} pour {target}. Ce n'est plus un hobby, c'est un job.",
        ),
        "en": (
            "🔥 {target}? Ambitious. ~{wins}, you'll have to hang on.",
            "😤 ~{wins} for {target}. We love ambition.",
            "🧗 {target} is a climb. Bring coffee and steady nerves.",
            "🚀 {target} in sight: ~{wins}. This will take some focus.",
            "💼 ~{wins} for {target}. That's not a hobby anymore, that's a job.",
        ),
    },
    "goal_set_hopeful": {
        "fr": (
            "🙏 {target}… ~{wins}. L'espoir fait vivre.",
            "🌈 ~{wins} pour {target}. On a le droit de rêver.",
            "🕯️ {target}. On allume un cierge et on y croit.",
            "🍀 ~{wins} jusqu'à {target}. Il va falloir un peu de chance. Beaucoup, en fait.",
            "📿 {target} ? Courage. Et prie pour tes mates.",
        ),
        "en": (
            "🙏 {target}… ~{wins}. Hope keeps us alive.",
            "🌈 ~{wins} for {target}. Dreaming is allowed.",
            "🕯️ {target}. Let's light a candle and believe.",
            "🍀 ~{wins} to {target}. You'll need a bit of luck. A lot, actually.",
            "📿 {target}? Good luck. And pray for your teammates.",
        ),
    },
    "goal_set_crazy": {
        "fr": (
            "🤯 {target} depuis là ? ~{wins}. T'as vu l'heure ?",
            "🚑 ~{wins} pour {target}. Quelqu'un peut vérifier qu'il va bien ?",
            "🎢 {target}… on admire le courage, on s'inquiète pour la santé mentale.",
            "📞 ~{wins} pour {target}. On prévient ta famille qu'on ne te reverra pas ?",
            "🧠 {target} ? Respect. Ton cerveau, par contre, on s'inquiète.",
        ),
        "en": (
            "🤯 {target} from there? ~{wins}. Have you seen the time?",
            "🚑 ~{wins} for {target}. Can someone check they're okay?",
            "🎢 {target}… we admire the courage, we worry about the mental health.",
            "📞 ~{wins} for {target}. Should we tell your family they won't see you again?",
            "🧠 {target}? Respect. Your brain, though, we're worried about.",
        ),
    },
    "goal_set_delusional": {
        "fr": (
            "🤡 De {current} à {target} ? ~{wins}. Le délire est total, on adore.",
            "🛸 {current} → {target}. ~{wins}. Même les aliens n'y croient pas.",
            "🎪 {target} depuis {current}… le cirque est en ville et t'es la tête d'affiche.",
            "🦄 ~{wins} pour passer de {current} à {target}. Les licornes existent aussi, paraît-il.",
            "🏔️ {current} → {target}, c'est l'Everest en tongs. Bonne chance (sincèrement).",
        ),
        "en": (
            "🤡 From {current} to {target}? ~{wins}. Total delusion, we love it.",
            "🛸 {current} → {target}. ~{wins}. Even aliens don't believe it.",
            "🎪 {target} from {current}… the circus is in town and you're headlining.",
            "🦄 ~{wins} to go from {current} to {target}. Unicorns exist too, apparently.",
            "🏔️ {current} → {target} is Everest in flip-flops. Good luck (sincerely).",
        ),
    },
    "goal_set_unranked": {
        "fr": (
            "❔ Pas encore classé et déjà {target} en tête ? Les placements d'abord, champion.",
            "🎲 Objectif {target} sans rang de départ : on lance les dés.",
            "❔ {target} depuis nulle part. On en reparle après les placements.",
            "🫣 Unranked → {target}. On attend les placements pour savoir s'il faut rire.",
            "🎯 {target} noté. Reste à savoir d'où tu pars…",
        ),
        "en": (
            "❔ Not even ranked and already dreaming of {target}? Placements first, champ.",
            "🎲 {target} with no starting rank: let's roll the dice.",
            "❔ {target} from nowhere. We'll talk again after placements.",
            "🫣 Unranked → {target}. Waiting for placements to know whether to laugh.",
            "🎯 {target} noted. Now we just need to know where you start…",
        ),
    },
    "goal_set_unranked_crazy": {
        "fr": (
            "🤡 Unranked et {target} en objectif ? T'es complètement fou. On adore.",
            "🚀 Zéro rang, objectif {target}. L'audace, c'est gratuit.",
            "🧠 Unranked → {target}… On prévient Faker ou tu t'en charges ?",
            "🛸 {target} sans même avoir fait tes placements. Ça a le mérite d'être clair.",
            "🎪 Unranked → {target} : le plan est simple, la réalité un peu moins.",
        ),
        "en": (
            "🤡 Unranked and aiming for {target}? You're completely insane. We love it.",
            "🚀 Zero rank, {target} goal. Audacity is free.",
            "🧠 Unranked → {target}… Do we warn Faker or will you?",
            "🛸 {target} without even playing placements. At least it's clear.",
            "🎪 Unranked → {target}: the plan is simple, reality a bit less.",
        ),
    },
    "goal_set_rush": {
        "fr": (
            "⏱️ ~{wins} en {days} j pour {target} ? Tu comptes dormir quand ?",
            "☕ {days} j pour ~{wins}. Prévois des litres de café.",
            "🏃 ~{wins} en {days} j : ce n'est plus un objectif, c'est un marathon.",
            "📆 {target} en {days} j ? Faudra jouer la nuit, le jour, et pendant les repas.",
            "🔋 ~{wins} en {days} j. Ton clavier a signé pour ça ?",
        ),
        "en": (
            "⏱️ ~{wins} in {days} days for {target}? When are you planning to sleep?",
            "☕ {days} days for ~{wins}. Stock up on coffee.",
            "🏃 ~{wins} in {days} days: that's not a goal, that's a marathon.",
            "📆 {target} in {days} days? You'll have to play at night, by day, and during meals.",
            "🔋 ~{wins} in {days} days. Did your keyboard sign up for this?",
        ),
    },
    "goal_state_unranked": {
        "fr": (
            "❔ Pas encore classé : les placements d'abord !",
            "❔ Toujours unranked. Les placements ne vont pas se jouer tout seuls.",
            "❔ Pas de rang, pas de progression : direction la file classée !",
            "❔ Unranked… on attend toujours les placements 👀",
            "❔ Un rang, ça commence par une classée. Juste une. Allez.",
            "❔ Toujours pas de placements ? Le ladder t'attend.",
        ),
        "en": (
            "❔ Not ranked yet: placements first!",
            "❔ Still unranked. Placements won't play themselves.",
            "❔ No rank, no progress: time to queue up for ranked!",
            "❔ Unranked… still waiting on those placements 👀",
            "❔ A rank starts with one ranked game. Just one. Go.",
            "❔ Still no placements? The ladder is waiting.",
        ),
    },
    "goal_state_below_start": {
        "fr": (
            "📉 Objectif {target}… et le voilà en {current}. Le goal, c'est vers le haut 💀",
            "📉 {current} ? L'objectif c'était {target}, pas l'inverse 🙃",
            "📉 Plus bas qu'au départ : {target} s'éloigne, {current} s'installe.",
            "📉 Marche arrière enclenchée : {current}, alors qu'on visait {target} 🚗💨",
            "📉 On visait {target}, on visite {current}. Joli détour.",
            "📉 {current}… quelqu'un a confondu objectif et point de chute ?",
        ),
        "en": (
            "📉 Aiming for {target}… and now down in {current}. The goal is *up* 💀",
            "📉 {current}? The goal was {target}, not the other way around 🙃",
            "📉 Lower than the start: {target} drifts away, {current} settles in.",
            "📉 Reverse gear engaged: {current}, while aiming for {target} 🚗💨",
            "📉 Aiming for {target}, sightseeing in {current}. Nice detour.",
            "📉 {current}… did someone mix up the goal and the landing spot?",
        ),
    },
    "goal_state_close": {
        "fr": (
            "🔥 Plus que {remaining} LP, ~{wins} et c'est plié !",
            "🔥 {remaining} LP. C'est rien. ~{wins} et on fête ça.",
            "🔥 Ça sent bon : plus que {remaining} LP (~{wins}).",
            "🔥 Si proche… {remaining} LP, ~{wins}. Pas le moment de tilter.",
            "🔥 Dernière ligne droite : {remaining} LP, soit ~{wins}.",
            "🔥 {remaining} LP du but. On ne lâche RIEN.",
        ),
        "en": (
            "🔥 Only {remaining} LP left, ~{wins} and it's done!",
            "🔥 {remaining} LP. That's nothing. ~{wins} and we celebrate.",
            "🔥 Smells good: just {remaining} LP left (~{wins}).",
            "🔥 So close… {remaining} LP, ~{wins}. Not the time to tilt.",
            "🔥 Final stretch: {remaining} LP, about ~{wins}.",
            "🔥 {remaining} LP from the goal. Don't let go.",
        ),
    },
    "goal_state_on_track": {
        "fr": (
            "📈 En bonne voie, encore ~{wins}.",
            "📈 Plus de la moitié du chemin, encore ~{wins}.",
            "📈 Ça avance bien : ~{wins} et c'est fait.",
            "📈 Le plus dur est fait, reste ~{wins}.",
            "📈 Bon rythme, garde le cap : ~{wins}.",
            "📈 On y croit : encore ~{wins} à aller chercher.",
        ),
        "en": (
            "📈 On track, ~{wins} to go.",
            "📈 Over halfway there, ~{wins} to go.",
            "📈 Going well: ~{wins} and it's done.",
            "📈 The hardest part is done, ~{wins} left.",
            "📈 Good pace, stay the course: ~{wins}.",
            "📈 We believe: ~{wins} still to grab.",
        ),
    },
    "goal_state_far": {
        "fr": (
            "🐢 Encore du chemin : ~{wins} nettes.",
            "🐢 La route est longue : ~{wins} nettes.",
            "🐢 ~{wins} nettes. On n'est pas pressés… si ?",
            "🐢 Pas à pas : il reste ~{wins} nettes.",
            "🐢 Le sommet est loin, ~{wins} nettes. Prévois des snacks.",
            "🐢 Ça grimpe doucement : ~{wins} nettes à faire.",
        ),
        "en": (
            "🐢 Still a long way: ~{wins} net.",
            "🐢 Long road ahead: ~{wins} net.",
            "🐢 ~{wins} net. We're not in a hurry… are we?",
            "🐢 Step by step: ~{wins} net left.",
            "🐢 The summit is far, ~{wins} net. Pack snacks.",
            "🐢 Slowly climbing: ~{wins} net to go.",
        ),
    },
    "goal_state_rush": {
        "fr": (
            "⏳ Il va falloir accélérer : ~{wins} en {days} j.",
            "⏳ ~{wins} en {days} j. C'est le moment de spam la file.",
            "⏳ Chrono lancé : ~{wins} à faire en {days} j.",
            "⏳ {days} j pour ~{wins}. Annule tes plans.",
            "⏳ Mode sprint : ~{wins} en {days} j, pas une de moins.",
        ),
        "en": (
            "⏳ Time to speed up: ~{wins} in {days} days.",
            "⏳ ~{wins} in {days} days. Time to spam the queue.",
            "⏳ Clock is ticking: ~{wins} to get in {days} days.",
            "⏳ {days} days for ~{wins}. Cancel your plans.",
            "⏳ Sprint mode: ~{wins} in {days} days, not one less.",
        ),
    },
    "goal_state_failed": {
        "fr": (
            "💀 Date limite dépassée : {target} raté. Il reste les regrets.",
            "💀 Le temps est écoulé, {target} attendra. Une autre fois peut-être.",
            "💀 {target} ? Ce sera pour la prochaine fois.",
            "💀 Rideau : {target} n'est pas venu. On en reparle au prochain `/goal set`.",
            "💀 Objectif {target} : raté. Mais on a passé de bons moments… non ?",
        ),
        "en": (
            "💀 Deadline passed: {target} missed. Only regrets remain.",
            "💀 Time's up, {target} will have to wait. Maybe next time.",
            "💀 {target}? Maybe next time.",
            "💀 Curtain: {target} never came. See you at the next `/goal set`.",
            "💀 {target} goal: missed. But we had a good time… right?",
        ),
    },
    "goal_inactive": {
        "fr": (
            "😴 Aucune classée depuis {days} jours, le {target} ne viendra pas tout seul.",
            "😴 {days} jours sans classée. Le {target} commence à se sentir seul.",
            "😴 Ça fait {days} jours… la file classée s'ennuie de toi.",
            "😴 {days} jours de pause. Le {target}, ça se mérite.",
            "😴 {days} jours sans classée. Vacances ou peur du ladder ?",
            "😴 Le client LoL prend la poussière depuis {days} jours.",
        ),
        "en": (
            "😴 No ranked game for {days} days, {target} won't come by itself.",
            "😴 {days} days without ranked. {target} is getting lonely.",
            "😴 It's been {days} days… the ranked queue misses you.",
            "😴 {days} days off. {target} has to be earned.",
            "😴 {days} days without ranked. Holidays or ladder anxiety?",
            "😴 The LoL client has been gathering dust for {days} days.",
        ),
    },
    "goal_reached_alert": {
        "fr": (
            "🎉 {who} **{player}** a atteint son objectif **{target}** ! GG ! Prochain objectif ? `/goal set`",
            "🏆 {who} **{player}** est **{target}** ! Objectif rempli, respect. On vise plus haut ? `/goal set`",
            "🎉 {who} Mission accomplie : **{player}** décroche **{target}** ! Qui paie sa tournée ?",
            "🥳 {who} **{player}** l'a fait : **{target}** ! Le ladder tremble. Prochain objectif ? `/goal set`",
            "🎉 {who} **{target}** pour **{player}** ! Ils disaient que c'était impossible (personne ne disait ça).",
        ),
        "en": (
            "🎉 {who} **{player}** reached their goal: **{target}**! GG! Next goal? `/goal set`",
            "🏆 {who} **{player}** is **{target}**! Goal done, respect. Aim higher? `/goal set`",
            "🎉 {who} Mission accomplished: **{player}** gets **{target}**! Who's buying the next round?",
            "🥳 {who} **{player}** did it: **{target}**! The ladder trembles. Next goal? `/goal set`",
            "🎉 {who} **{target}** for **{player}**! They said it was impossible (nobody said that).",
        ),
    },
    "goal_close_alert": {
        "fr": (
            "🔥 {who} **{player}** n'est plus qu'à **{remaining} LP** de **{target}**, ne lâche rien !",
            "🔥 {who} **{target}** en ligne de mire : plus que **{remaining} LP** pour **{player}** !",
            "🔥 {who} **{player}**, plus que **{remaining} LP** avant **{target}**. Pas de dodge, pas de tilt !",
            "🔥 {who} **{remaining} LP**. C'est tout ce qui sépare **{player}** de **{target}**.",
            "🔥 {who} **{player}** sent déjà l'odeur du **{target}** : **{remaining} LP** restants !",
        ),
        "en": (
            "🔥 {who} **{player}** is only **{remaining} LP** away from **{target}**, keep going!",
            "🔥 {who} **{target}** in sight: only **{remaining} LP** left for **{player}**!",
            "🔥 {who} **{player}**, only **{remaining} LP** before **{target}**. No dodge, no tilt!",
            "🔥 {who} **{remaining} LP**. That's all that separates **{player}** from **{target}**.",
            "🔥 {who} **{player}** can already smell **{target}**: **{remaining} LP** left!",
        ),
    },
    # ── Alertes du salon : fin de partie, rang, tilt ──
    "game_finished": {
        "fr": (
            "🎮 {names} vient de terminer une partie !",
            "🎮 Fin de game pour {names} !",
            "🎮 {names} sort tout juste de game. Verdict ?",
            "🎮 Partie terminée pour {names}, voyons les dégâts…",
            "🎮 {names} a fini sa game, place au bilan !",
            "🎮 {names} est de retour. Les stats parlent :",
        ),
        "en": (
            "🎮 {names} just finished a game!",
            "🎮 Game over for {names}!",
            "🎮 {names} just got out of a game. Verdict?",
            "🎮 Game finished for {names}, let's see the damage…",
            "🎮 {names} wrapped up a game, time for the recap!",
            "🎮 {names} is back. The stats speak:",
        ),
    },
    "game_finished_many": {
        "fr": (
            "🎮 {names} viennent de terminer une partie !",
            "🎮 Fin de game pour {names} !",
            "🎮 {names} sortent de la même game. Qui a carry, qui a feed ?",
            "🎮 Partie terminée pour {names}. Qui paie l'addition ?",
            "🎮 {names} rentrent de game, voyons qui doit des excuses.",
            "🎮 Même partie pour {names}. Les stats vont trancher :",
        ),
        "en": (
            "🎮 {names} just finished a game!",
            "🎮 Game over for {names}!",
            "🎮 {names} are out of the same game. Who carried, who fed?",
            "🎮 Game finished for {names}. Who's paying the bill?",
            "🎮 {names} are back, let's see who owes an apology.",
            "🎮 Same game for {names}. The stats will decide:",
        ),
    },
    "tier_up": {
        "fr": (
            "🏆 {name} vient de **MONTER de division** ! {old} ➔ **{new}** 🎉",
            "🏆 {name} passe en **{new}** ! Adieu {old}, on ne te regrettera pas 👋",
            "🎉 {old} ➔ **{new}** : {name} change de catégorie !",
            "🚀 {name} décolle : bienvenue en **{new}** ! ({old}, c'est fini)",
            "👑 {name} est maintenant **{new}**. {old} ? Connais pas.",
            "🏆 Promotion validée pour {name} : {old} ➔ **{new}** 🥳",
        ),
        "en": (
            "🏆 {name} just **MOVED UP a tier**! {old} ➔ **{new}** 🎉",
            "🏆 {name} reaches **{new}**! Bye {old}, we won't miss you 👋",
            "🎉 {old} ➔ **{new}**: {name} moves up a league!",
            "🚀 {name} takes off: welcome to **{new}**! ({old} is over)",
            "👑 {name} is now **{new}**. {old}? Never heard of it.",
            "🏆 Promotion confirmed for {name}: {old} ➔ **{new}** 🥳",
        ),
    },
    "rank_up": {
        "fr": (
            "📈 {name} a rank up ! ({old} ➔ **{new}**)",
            "📈 {name} grimpe : {old} ➔ **{new}**",
            "📈 Une division de plus pour {name} : **{new}** !",
            "📈 {name} monte d'un cran : **{new}** ({old}, oublié)",
            "📈 {old} ➔ **{new}**, {name} est en forme !",
            "📈 {name} gravit les échelons : **{new}** !",
        ),
        "en": (
            "📈 {name} ranked up! ({old} ➔ **{new}**)",
            "📈 {name} climbs: {old} ➔ **{new}**",
            "📈 One more division for {name}: **{new}**!",
            "📈 {name} goes up a notch: **{new}** ({old}, forgotten)",
            "📈 {old} ➔ **{new}**, {name} is on fire!",
            "📈 {name} climbs the ladder: **{new}**!",
        ),
    },
    "tier_down": {
        "fr": (
            "💀 {name} vient de **DESCENDRE de division** ({old} ➔ **{new}**)... Décidément, LoL c'est pas fait pour tout le monde 🥶",
            "💀 {old} ➔ **{new}**. {name}, on t'avait dit de ne pas lancer cette dernière game.",
            "🪦 RIP {old}. {name} atterrit en **{new}**.",
            "📉 {name} redécouvre **{new}**. Les souvenirs remontent ?",
            "🥶 {name} chute en **{new}**. {old}, c'était bien tant que ça a duré.",
            "💀 Bienvenue en **{new}**, {name}. Fais comme chez toi, tu risques de rester un moment.",
        ),
        "en": (
            "💀 {name} just **DROPPED a tier** ({old} ➔ **{new}**)... LoL clearly isn't for everyone 🥶",
            "💀 {old} ➔ **{new}**. {name}, we told you not to queue that last game.",
            "🪦 RIP {old}. {name} lands in **{new}**.",
            "📉 {name} rediscovers **{new}**. Bringing back memories?",
            "🥶 {name} falls to **{new}**. {old} was nice while it lasted.",
            "💀 Welcome to **{new}**, {name}. Make yourself at home, you might stay a while.",
        ),
    },
    "rank_down": {
        "fr": (
            "📉 {name} a rank down ! ({old} ➔ **{new}**) Décidément, LoL c'est pas fait pour tout le monde 🥶",
            "📉 {name} recule d'un cran : **{new}**.",
            "📉 {old} ➔ **{new}**. {name}, une petite pause s'impose ?",
            "📉 Oups, {name} redescend en **{new}**.",
            "📉 {name} perd une division ({old} ➔ **{new}**). Le ladder est cruel.",
            "📉 **{new}** pour {name}. On a connu des jours meilleurs.",
        ),
        "en": (
            "📉 {name} ranked down! ({old} ➔ **{new}**) LoL clearly isn't for everyone 🥶",
            "📉 {name} steps back a notch: **{new}**.",
            "📉 {old} ➔ **{new}**. {name}, maybe take a short break?",
            "📉 Oops, {name} drops back to **{new}**.",
            "📉 {name} loses a division ({old} ➔ **{new}**). The ladder is cruel.",
            "📉 **{new}** for {name}. We've seen better days.",
        ),
    },
    # ── Récap de session : verdict (voir sessions.verdict) ──
    "session_one_win": {
        "fr": (
            "🎯 **{player}** : une game, une victoire, au lit. La discipline des champions.",
            "🎯 **{player}** a gagné sa seule partie et s'est arrêté là. Personne ne fait ça. Respect.",
            "🎯 Une victoire et on éteint : **{player}** a compris quelque chose que le serveur ignore.",
            "🎯 **{player}** : 1 game, 1 win. Le ratio parfait, à encadrer.",
            "🎯 **{player}** a pris ses LP et s'est enfui. Le braquage parfait.",
        ),
        "en": (
            "🎯 **{player}**: one game, one win, bedtime. Champion discipline.",
            "🎯 **{player}** won their only game and stopped there. Nobody does that. Respect.",
            "🎯 One win and log off: **{player}** understood something the rest of the server didn't.",
            "🎯 **{player}**: 1 game, 1 win. The perfect ratio, frame it.",
            "🎯 **{player}** grabbed the LP and ran. The perfect heist.",
        ),
    },
    "session_one_loss": {
        "fr": (
            "🚪 **{player}** a lancé une game, l'a perdue, et a fermé le jeu. Rage quit maîtrisé.",
            "🚪 Une défaite et ciao : **{player}** a choisi la santé mentale.",
            "🚪 **{player}** : 1 game, 1 défaite. Le jeu a parlé, il n'y avait rien à ajouter.",
            "🚪 **{player}** : venu, battu, reparti. Court, mais intense.",
            "🚪 Une seule partie pour **{player}**, et ce n'était pas la bonne. Revanche demain ?",
        ),
        "en": (
            "🚪 **{player}** queued one game, lost it, and closed the client. Controlled rage quit.",
            "🚪 One loss and gone: **{player}** chose mental health.",
            "🚪 **{player}**: 1 game, 1 loss. The game has spoken, nothing to add.",
            "🚪 **{player}** came, lost, and left. Short but intense.",
            "🚪 Just one game for **{player}**, and it wasn't the right one. Rematch tomorrow?",
        ),
    },
    "session_flawless": {
        "fr": (
            "🏆 **{player}** : {games}, zéro défaite. Session parfaite, on ne touche plus à rien.",
            "🏆 Sans-faute pour **{player}** : {games}, toutes gagnées. Le smurf est démasqué ?",
            "🏆 **{player}** a tout gagné. Profite, ça n'arrivera plus jamais.",
            "🏆 **{player}** : {games}, toutes gagnées (oui, toutes). Va te coucher sur cette note.",
            "🏆 Session immaculée pour **{player}**. Les mates ont dû être échangés à la naissance.",
            "🏆 **{player}** sort de {games} sans une défaite. Screenshot, encadre, accroche au mur.",
        ),
        "en": (
            "🏆 **{player}**: {games}, zero losses. Perfect session, don't touch anything.",
            "🏆 Flawless run for **{player}**: {games}, all won. Smurf confirmed?",
            "🏆 **{player}** won everything. Enjoy it, it will never happen again.",
            "🏆 **{player}**: {games}, every single one won. Go to bed on that note.",
            "🏆 Spotless session for **{player}**. Someone swapped their teammates at birth.",
            "🏆 **{player}** walks out of {games} unbeaten. Screenshot it, frame it, hang it up.",
        ),
    },
    "session_disaster": {
        "fr": (
            "💀 **{player}** : {games}, toutes perdues. On appelle ça une soirée blanche.",
            "💀 **{player}** a perdu tout ce qu'il y avait à perdre ({games}). Et a quand même relancé.",
            "💀 Zéro victoire pour **{player}**. Le bouton « Jouer » n'était pas obligatoire.",
            "💀 **{player}** : {games}, aucune victoire. Le client LoL demande s'il peut se désinstaller lui-même.",
            "💀 Session à effacer pour **{player}**. Personne n'en parlera. Sauf nous.",
            "💀 **{player}** a enchaîné les défaites comme d'autres enchaînent les épisodes. Que des défaites.",
        ),
        "en": (
            "💀 **{player}**: {games}, all lost. A clean sweep, just the wrong way.",
            "💀 **{player}** lost everything there was to lose ({games}). And still queued again.",
            "💀 Zero wins for **{player}**. The Play button was not mandatory.",
            "💀 **{player}**: {games}, not a single win. The client is asking if it can uninstall itself.",
            "💀 Session to forget for **{player}**. Nobody will talk about it. Except us.",
            "💀 **{player}** binged losses like other people binge episodes.",
        ),
    },
    "session_should_have_stopped": {
        "fr": (
            "🛑 Après {stop}, **{player}** était à {wins_then}V-{losses_then}D. Il fallait s'arrêter là. Bilan final : {wins}V-{losses}D.",
            "🛑 **{player}** à {wins_then}V-{losses_then}D après {stop} : la soirée parfaite pour aller dormir. Choix retenu : finir à {wins}V-{losses}D.",
            "🛑 « Allez, une dernière. » — **{player}**, à {wins_then}V-{losses_then}D, juste avant de finir à {wins}V-{losses}D.",
            "🛑 **{player}** avait tout : {wins_then}V-{losses_then}D après {stop}. Puis la gourmandise. {wins}V-{losses}D.",
            "🛑 Le meilleur moment de la soirée de **{player}**, c'était après {stop}. Tout ce qui a suivi est à jeter.",
            "🛑 **{player}** a transformé un {wins_then}V-{losses_then}D en {wins}V-{losses}D. Savoir s'arrêter, c'est un skill aussi.",
        ),
        "en": (
            "🛑 After {stop}, **{player}** was {wins_then}W-{losses_then}L. That was the time to stop. Final score: {wins}W-{losses}L.",
            "🛑 **{player}** at {wins_then}W-{losses_then}L after {stop}: the perfect night to go to bed. They chose {wins}W-{losses}L instead.",
            '🛑 "One last game." — **{player}**, at {wins_then}W-{losses_then}L, right before ending at {wins}W-{losses}L.',
            "🛑 **{player}** had it all: {wins_then}W-{losses_then}L after {stop}. Then greed kicked in. {wins}W-{losses}L.",
            "🛑 The best moment of **{player}**'s night was after {stop}. Everything after that goes in the bin.",
            "🛑 **{player}** turned {wins_then}W-{losses_then}L into {wins}W-{losses}L. Knowing when to stop is a skill too.",
        ),
    },
    "session_comeback": {
        "fr": (
            "🔄 **{player}** était à {wins_then}V-{losses_then}D après {stop}… et finit à {wins}V-{losses}D. Remontada !",
            "🔄 Mené {wins_then}V-{losses_then}D, **{player}** n'a rien lâché : {wins}V-{losses}D au final. Respect.",
            "🔄 **{player}** a frôlé la soirée catastrophe ({wins_then}V-{losses_then}D) avant de tout retourner. {wins}V-{losses}D.",
            "🔄 À {wins_then}V-{losses_then}D, la tombe était creusée. **{player}** finit à {wins}V-{losses}D.",
            "🔄 **{player}** : départ en enfer, arrivée au paradis. {wins}V-{losses}D, rien que ça.",
            "🔄 À {wins_then}V-{losses_then}D, n'importe qui aurait éteint le PC. Pas **{player}**.",
        ),
        "en": (
            "🔄 **{player}** was {wins_then}W-{losses_then}L after {stop}… and ends at {wins}W-{losses}L. What a comeback!",
            "🔄 Down {wins_then}W-{losses_then}L, **{player}** never gave up: {wins}W-{losses}L in the end. Respect.",
            "🔄 **{player}** nearly had a disaster night ({wins_then}W-{losses_then}L) before turning it around. {wins}W-{losses}L.",
            "🔄 Everyone had buried them at {wins_then}W-{losses_then}L. **{player}** ends at {wins}W-{losses}L.",
            "🔄 **{player}**: started in hell, finished in heaven. {wins}W-{losses}L, no less.",
            "🔄 At {wins_then}W-{losses_then}L, anyone would have turned the PC off. Not **{player}**.",
        ),
    },
    "session_good": {
        "fr": (
            "😎 Bonne soirée pour **{player}** : {wins}V-{losses}D. On valide.",
            "😎 **{player}** termine dans le vert, {wins}V-{losses}D. Pas parfait, mais propre.",
            "😎 {wins}V-{losses}D pour **{player}**. Le ladder a reçu plus qu'il n'a donné.",
            "😎 **{player}** s'arrête au bon moment, sur un {wins}V-{losses}D. Rare, donc on le note.",
            "😎 Session rentable pour **{player}** ({wins}V-{losses}D). Les mates étaient de bonne humeur.",
        ),
        "en": (
            "😎 Good night for **{player}**: {wins}W-{losses}L. Approved.",
            "😎 **{player}** finishes in the green, {wins}W-{losses}L. Not perfect, but clean.",
            "😎 {wins}W-{losses}L for **{player}**. The ladder gave more than it took.",
            "😎 **{player}** stops at the right time, on {wins}W-{losses}L. Rare, so we're writing it down.",
            "😎 Profitable session for **{player}** ({wins}W-{losses}L). The teammates were in a good mood.",
        ),
    },
    "session_even": {
        "fr": (
            "😐 **{player}** : {games} pour finir à égalité. Tout ça pour ça.",
            "😐 Autant de victoires que de défaites pour **{player}**. Une soirée pour rien, mais une belle soirée pour rien.",
            "😐 **{player}** a joué {games} pour revenir exactement au point de départ. Efficace.",
            "😐 Bilan nul pour **{player}**. Le ladder n'a même pas remarqué son passage.",
            "😐 **{player}** : {games}, zéro progrès. Mais zéro dégât non plus, on prend.",
        ),
        "en": (
            "😐 **{player}**: {games} to end up even. All that for nothing.",
            "😐 As many wins as losses for **{player}**. A night for nothing, but a nice night for nothing.",
            "😐 **{player}** played {games} to end up exactly where they started. Efficient.",
            "😐 Even session for **{player}**. The ladder didn't even notice.",
            "😐 **{player}**: {games}, zero progress. Zero damage either, we'll take it.",
        ),
    },
    "session_bad": {
        "fr": (
            "📉 **{player}** finit à {wins}V-{losses}D. Demain sera un autre jour (pire, sûrement).",
            "📉 Session dans le rouge pour **{player}** : {wins}V-{losses}D. La faute au jungler, évidemment.",
            "📉 {wins}V-{losses}D pour **{player}**. Les LP sont partis financer les vacances des adversaires.",
            "📉 **{player}** : {wins}V-{losses}D. Ce n'était pas la soirée, ni la semaine, ni peut-être le jeu.",
            "📉 **{player}** a donné plus de LP que reçu ({wins}V-{losses}D). Très généreux.",
            "📉 Soirée compliquée pour **{player}** : {wins}V-{losses}D. On fera semblant de ne pas avoir vu.",
        ),
        "en": (
            "📉 **{player}** ends at {wins}W-{losses}L. Tomorrow is another day (probably worse).",
            "📉 Session in the red for **{player}**: {wins}W-{losses}L. The jungler's fault, obviously.",
            "📉 {wins}W-{losses}L for **{player}**. Those LP went to fund the enemy team's holidays.",
            "📉 **{player}**: {wins}W-{losses}L. Wrong night, wrong week, maybe wrong game.",
            "📉 **{player}** gave away more LP than they took ({wins}W-{losses}L). Very generous.",
            "📉 Rough night for **{player}**: {wins}W-{losses}L. We'll pretend we didn't see it.",
        ),
    },
    "session_marathon": {
        "fr": (
            "🥵 {games} et {time} de jeu d'affilée. Pense à boire de l'eau et à voir la lumière du jour.",
            "🥵 {games} d'affilée ({time}). La chaise porte maintenant ta forme.",
            "🥵 {time} de jeu non-stop. Ta famille a lancé un avis de recherche.",
            "🥵 {games} en une session : ce n'est plus du jeu, c'est un deuxième travail.",
            "🥵 {time} devant LoL. Le soleil s'est levé, couché, et s'inquiète.",
        ),
        "en": (
            "🥵 {games} and {time} of play in a row. Remember water and daylight exist.",
            "🥵 {games} in a row ({time}). The chair has taken your shape.",
            "🥵 {time} of non-stop play. Your family filed a missing person report.",
            "🥵 {games} in one session: that's not a game anymore, that's a second job.",
            "🥵 {time} in front of LoL. The sun rose, set, and is getting worried.",
        ),
    },
    "tilt": {
        "fr": (
            "🚨 **Alerte tilt** : **{player}** enchaîne {count} défaites d'affilée, quelqu'un lui prend son clavier ⌨️🔥",
            "🚨 **{player}** : {count} défaites d'affilée. Pose la souris, va boire un verre d'eau 💧",
            "🚨 {count} défaites de suite pour **{player}**. Le ladder n'en peut plus, toi non plus.",
            "🚨 **Alerte tilt** : **{player}** à {count} défaites d'affilée. Désinstaller reste une option.",
            "🚨 **{player}** vient d'en perdre {count} de suite. Ce n'est pas toi, c'est tes mates (non).",
            "🚨 {count} défaites d'affilée : **{player}**, la file classée te dit d'aller dormir 😴",
        ),
        "en": (
            "🚨 **Tilt alert**: **{player}** has lost {count} games in a row, someone take their keyboard away ⌨️🔥",
            "🚨 **{player}**: {count} losses in a row. Put the mouse down, go drink some water 💧",
            "🚨 {count} straight losses for **{player}**. The ladder can't take it, and neither can you.",
            "🚨 **Tilt alert**: **{player}** is on {count} losses in a row. Uninstalling is still an option.",
            "🚨 **{player}** just lost {count} in a row. It's not you, it's your teammates (it's you).",
            "🚨 {count} losses in a row: **{player}**, the ranked queue says go to bed 😴",
        ),
    },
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


def variant_count(lang: str, key: str) -> int:
    texts = MESSAGE_VARIANTS[key]
    return len(texts.get(lang) or texts[DEFAULT_LANGUAGE])


def variant(lang: str, key: str, index: int, **kwargs: object) -> str:
    """Une des formulations de `key` : la n° `index` (modulo leur nombre)."""
    texts = MESSAGE_VARIANTS[key]
    options = texts.get(lang) or texts[DEFAULT_LANGUAGE]
    return options[index % len(options)].format(**kwargs)


class VariantPicker:
    """Tire une formulation au hasard, sans reprendre celles utilisées récemment au même endroit.

    L'historique est tenu par « portée » (en pratique, le serveur Discord) et par message :
    la moitié des formulations d'un message, les plus récentes, sont exclues du tirage.
    Deux messages de suite sont donc toujours différents, et avec 6 formulations,
    trois messages de suite aussi.
    """

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()
        self._recent: dict[tuple[Hashable, str], deque[int]] = defaultdict(deque)

    def index(self, scope: Hashable, lang: str, key: str) -> int:
        count = variant_count(lang, key)
        recent = self._recent[(scope, key)]
        candidates = [i for i in range(count) if i not in recent] or list(range(count))
        index = self._rng.choice(candidates)
        recent.append(index)
        while len(recent) > count // 2:
            recent.popleft()
        return index

    def pick(self, scope: Hashable, lang: str, key: str, **kwargs: object) -> str:
        return variant(lang, key, self.index(scope, lang, key), **kwargs)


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
    "alert": "alerte",
    "Alert to simulate (end of game by default)": "Alerte à simuler (fin de partie par défaut)",
    "End of game": "Fin de partie",
    "Session recap": "Récap de session",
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
    "Riot name of the player (empty: your linked account)": "Nom Riot du joueur (vide : ton compte lié)",
    "Rank goals: set yours and see where everyone stands.": (
        "Objectifs de rang : fixe le tien et vois où chacun en est."
    ),
    "What to do": "Que faire",
    "Set my goal": "Fixer mon objectif",
    "See a goal": "Voir un objectif",
    "Whole server": "Tout le serveur",
    "Give up my goal": "Abandonner mon objectif",
    "Rank to reach (to set a goal)": "Rang à atteindre (pour fixer un objectif)",
    "rank": "rang",
    "division": "division",
    "Division to reach (IV by default, ignored for Master)": (
        "Division à atteindre (IV par défaut, ignorée pour Master)"
    ),
    "deadline": "date_limite",
    "Optional deadline, DD/MM/YYYY (e.g. 31/12/2026)": "Date limite facultative, JJ/MM/AAAA (ex : 31/12/2026)",
    "Iron": "Iron",
    "Bronze": "Bronze",
    "Silver": "Silver",
    "Gold": "Gold",
    "Platinum": "Platinum",
    "Emerald": "Emerald",
    "Diamond": "Diamond",
    "Master": "Master",
    "IV": "IV",
    "III": "III",
    "II": "II",
    "I": "I",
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
