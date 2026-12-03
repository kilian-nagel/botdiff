# BotDiff

Bot Discord qui suit des comptes League of Legends et poste un message dans un salon à la fin de chaque partie : champion, KDA, CS, dégâts, objets. Il signale aussi les montées et descentes de rang en Solo/Duo et les séries de victoires ou de défaites, et tient un classement hebdomadaire des joueurs suivis.

## Installation

Il faut :

- Docker et Docker Compose
- un bot Discord ([portail développeur](https://discord.com/developers/applications)), avec les scopes `bot` et `applications.commands` et les permissions `Send Messages`, `Embed Links`, `Use Application Commands`
- une clé API Riot ([portail développeur Riot](https://developer.riotgames.com/))

```bash
git clone git@github.com:obitw/botdiff.git
cd botdiff
cp .env.example .env   # puis renseigner DISCORD_TOKEN et RIOT_API_KEY
docker compose up -d
```

Variables du `.env` :

| Variable           | Défaut      | Rôle                                                         |
| ------------------ | ----------- | ------------------------------------------------------------ |
| `DISCORD_TOKEN`    |             | Token du bot Discord                                         |
| `RIOT_API_KEY`     |             | Clé API Riot                                                 |
| `RIOT_PLATFORM`    | `euw1`      | Serveur de jeu des joueurs suivis (`euw1`, `eun1`, `na1`, `kr`…) |
| `RIOT_REGION`      | déduite     | Région de routage, déduite du serveur (`euw1` → `europe`)    |
| `RIOT_RATE_LIMITS` | `20:1,100:120` | Limites de débit de la clé (`requêtes:secondes`)         |
| `BOTDIFF_DATA_DIR` | `/app/data` | Dossier de la base SQLite                                    |
| `BOTDIFF_TIMEZONE` | `Europe/Paris` | Fuseau des semaines du classement et de l'heure du récap  |

## Utilisation avec Docker

```bash
docker compose logs -f                     # logs
docker compose restart                     # redémarrer
git pull && docker compose up -d --build   # mettre à jour
```

La base SQLite est stockée dans le volume `botdiff_data`. Le bot tourne sous un utilisateur sans droits root.

## Déploiement automatique

Chaque push sur `main` lance `ruff` et `pytest`, puis, s'ils passent, se connecte en SSH au VPS pour faire `git pull` et `docker compose up -d --build` (`.github/workflows/deploy.yml`). Les pull requests lancent seulement les tests.

Secrets à créer dans l'environnement GitHub `production` (Settings → Environments) :

| Secret            | Contenu                                                        |
|-------------------|----------------------------------------------------------------|
| `VPS_HOST`        | IP ou domaine du VPS                                           |
| `VPS_USER`        | utilisateur SSH (membre du groupe `docker`)                    |
| `VPS_PORT`        | port SSH (facultatif, `22` par défaut)                         |
| `VPS_APP_DIR`     | chemin du dépôt cloné sur le VPS                               |
| `VPS_SSH_KEY`     | clé privée dédiée au déploiement                               |
| `VPS_KNOWN_HOSTS` | sortie de `ssh-keyscan -p <port> <host>`, lancée depuis ta machine |
| `DISCORD_NEWS_WEBHOOK` | URL du webhook du salon #github (facultatif)                |

Après chaque déploiement, la liste des changements (titre des pull requests mergées, ou message des commits poussés directement) est postée dans le salon #github via `DISCORD_NEWS_WEBHOOK` (`.github/scripts/announce.py`). Pour créer le webhook : Paramètres du salon → Intégrations → Webhooks → Nouveau webhook → Copier l'URL.

## Commandes

| Commande                      | Description                                                    |
| ----------------------------- | -------------------------------------------------------------- |
| `/setup_channel`              | Utilise le salon courant pour les alertes                      |
| `/language <langue>`          | Langue des messages du bot sur le serveur (français, anglais)  |
| `/add <riot_id> <tag> [membre]` | Ajoute un joueur à suivre, et le lie à un membre Discord     |
| `/remove <riot_id> [tag]`     | Retire un joueur                                               |
| `/link <riot_id> [tag] [membre]` | Lie un joueur suivi à un membre Discord (par défaut, soi) |
| `/unlink <riot_id> [tag]`     | Retire la liaison                                              |
| `/list`                       | Liste les joueurs suivis et leur membre Discord                |
| `/profile [riot_id] [tag]`    | Rangs, moyennes sur les 10 dernières parties, champions joués  |
| `/history [riot_id] [tag]`    | 5 dernières parties                                            |
| `/leaderboard [semaine]`      | Classement de la semaine : parties jouées et victoires         |
| `/goal set <rang> [division] [date_limite]` | Fixe son objectif de rang Solo/Duo (compte lié requis) |
| `/goal show [riot_id] [tag]`  | Où en est un joueur de son objectif (soi par défaut)           |
| `/goal remove`                | Abandonne son objectif                                         |
| `/goals`                      | Tous les objectifs du serveur                                  |
| `/test_alert <riot_id> <tag>` | Envoie l'alerte de la dernière partie, pour tester le rendu    |

Pendant la saisie, `/remove`, `/link`, `/unlink`, `/history` et `/profile` proposent les joueurs suivis sur le serveur. Le tag est facultatif pour un joueur suivi : il est retrouvé à partir du pseudo, sauf si plusieurs joueurs suivis portent le même. `/history` et `/profile` acceptent aussi n'importe quel autre Riot ID (avec son tag). Sans pseudo, ils affichent le compte lié à soi avec `/link` (s'il y en a plusieurs, il faut préciser le pseudo).

Chacun peut lier un compte à soi-même. Lier un compte à quelqu'un d'autre, ou reprendre un compte déjà lié à un autre membre, demande la permission « Gérer le serveur ». Un membre peut avoir plusieurs comptes ; un compte n'est lié qu'à un membre par serveur. Les messages du bot citent les membres sans les notifier.

Chaque commande marche aussi avec le préfixe `$`, comme sur Mudae : `$list`, `$history Faker#T1`, `$history Hide on bush#KR1`, `$leaderboard last week`, `$link Faker#T1 @membre`, `$language en`… Sans `#`, le tag est le mot suivant (`$add Faker T1`) ; les guillemets regroupent un argument (`$add "Hide on bush" KR1`). La réponse est postée dans le salon. Les commandes réservées (`$setup_channel`, `$language`, `$test_alert`) demandent la permission « Gérer le serveur ». Il faut activer l'intent **Message Content** du bot (portail développeur Discord → Bot → Privileged Gateway Intents).

Les messages du bot sont en français par défaut ; `/language` les passe en anglais pour tout le serveur. Les descriptions des commandes suivent la langue du client Discord de chacun (français, sinon anglais).

`/setup_channel`, `/language` et `/test_alert` sont réservées par défaut aux membres qui ont la permission « Gérer le serveur ». Les permissions de chaque commande se changent dans Paramètres du serveur > Intégrations.

## Fonctionnement

Toutes les 2 minutes, le bot récupère les derniers matchs de chaque joueur suivi (Match-V5) et les compare au dernier match déjà traité. Au premier passage, il enregistre seulement l'état actuel, sans envoyer d'alerte. Le rang Solo/Duo n'est vérifié qu'après une partie classée Solo/Duo.

Si plusieurs joueurs suivis étaient dans la même partie, un seul message est envoyé. Les boutons des messages (Profil, Détails) continuent de fonctionner après un redémarrage du bot.

Les requêtes vers l'API Riot respectent les limites de débit de la clé (`RIOT_RATE_LIMITS`). Un joueur suivi sur plusieurs serveurs n'est interrogé qu'une fois par cycle. Si Riot renvoie quand même une erreur 429, le bot attend le délai du header `Retry-After`. Une erreur sur un joueur n'empêche pas le traitement des autres.

Tous les joueurs suivis doivent être sur le même serveur (`RIOT_PLATFORM`). Un joueur d'un autre serveur de la même région (EUNE avec EUW, par exemple) aura ses parties détectées, mais pas son rang.

La clé API de développement Riot expire toutes les 24 h. Pour un usage permanent, il faut demander une clé personnelle ou de production.

## Classement hebdomadaire

Chaque partie classée (Solo/Duo, Flex) ou normale (Draft, Blind, Quickplay, Swiftplay) détectée est enregistrée, hors remakes. ARAM, Arena et modes spéciaux ne comptent pas. `/leaderboard` affiche deux classements pour la semaine en cours ou la précédente : le plus de parties jouées et le plus de victoires (à égalité, le meilleur taux de victoire l'emporte). Une semaine va du lundi 0 h au dimanche 23 h 59, dans le fuseau `BOTDIFF_TIMEZONE`.

Chaque lundi à 10 h, le bot poste le classement de la semaine écoulée dans le salon d'alerte, sur les serveurs où au moins un joueur a joué.

Seules les parties détectées par le bot comptent : rien n'est récupéré d'avant l'ajout d'un joueur, et si un joueur enchaîne plus de 5 parties pendant un arrêt du bot, seules les 5 dernières sont comptées. Retirer un joueur efface ses résultats.

## Objectifs de rang

Chacun fixe un rang Solo/Duo à atteindre avec `/goal set`, jusqu'à Master, avec une date limite facultative. Il faut d'abord avoir lié son compte avec `/link`. Un membre avec « Gérer le serveur » peut gérer l'objectif d'un autre compte, à condition que ce compte soit lié.

La distance se calcule en LP cumulés : une division vaut 100 LP. Le nombre de victoires restantes est estimé à environ 20 LP par victoire. La progression part du rang au moment où l'objectif est fixé ; pour un joueur non classé, elle part de sa première classée.

- **Chaque jour à 19 h**, le bot poste un point sur les objectifs en cours, sans mentionner personne : progression, LP gagnés ou perdus depuis la veille, compte à rebours si la date limite approche. Le ton dépend de la situation : tout proche, en bonne voie, encore loin, non classé, retombé sous son rang de départ, aucune classée depuis 3 jours.
- **Après une classée**, le membre lié est mentionné quand il atteint son objectif, et une seule fois quand il passe à moins d'une division.
- **Date limite dépassée** : l'objectif est annoncé comme raté au point suivant, puis clos.

## Structure

```
main.py             point d'entrée (lecture de la configuration)
bot.py              classe du bot : chargement des cogs, boutons persistants
cogs/tracking.py    boucle de suivi des parties
cogs/commands.py    commandes slash
services.py         chargement profil / historique, messages d'erreur
riot_api.py         client de l'API Riot, limiteur de débit
models.py           données d'un match (Match, Participant, PlayerRef)
ranks.py            comparaison des rangs, messages de montée / descente
leaderboard.py      classement hebdomadaire : bornes de la semaine, tri
goals.py            objectifs de rang : distance, progression, état
database.py         stockage SQLite et migrations
embeds/             rendu Discord : cartes de partie, profil, images, boutons
tests/              tests pytest
```

## Développement

Lancer le bot sans Docker :

```bash
pip install -r requirements.txt
BOTDIFF_DATA_DIR=./data python main.py
```

Tests (hors ligne, l'API Riot, Discord et Data Dragon sont simulés) et lint :

```bash
pip install -r requirements-dev.txt
pytest
ruff check . && ruff format --check .
```
