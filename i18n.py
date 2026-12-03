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
    # ── Files de jeu ───────────────────────────────────────
    "queue_420": {"fr": "Classée Solo/Duo", "en": "Ranked Solo/Duo"},
    "queue_440": {"fr": "Classée Flex", "en": "Ranked Flex"},
}


# ── Variantes : plusieurs formulations, pour ne pas lire la même phrase chaque jour ──
# Chaque variante n'utilise que des paramètres présents dans la première.
MESSAGE_VARIANTS: dict[str, dict[str, tuple[str, ...]]] = {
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


def variant(lang: str, key: str, rotation: int, **kwargs: object) -> str:
    """Une des formulations de `key` : la n° `rotation` (modulo leur nombre)."""
    texts = MESSAGE_VARIANTS[key]
    options = texts.get(lang) or texts[DEFAULT_LANGUAGE]
    return options[rotation % len(options)].format(**kwargs)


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
    "Riot name of the player (empty: your linked account)": "Nom Riot du joueur (vide : ton compte lié)",
    "Rank goals: set yours and see where you stand.": "Objectifs de rang : fixe le tien et vois où tu en es.",
    "Set your rank goal (Solo/Duo).": "Fixer ton objectif de rang (Solo/Duo).",
    "Show where a player stands on their goal.": "Voir où un joueur en est de son objectif.",
    "Give up a goal.": "Abandonner un objectif.",
    "Every goal on this server and where everyone stands.": (
        "Tous les objectifs du serveur et où chacun en est."
    ),
    "rank": "rang",
    "Rank to reach": "Rang à atteindre",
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
