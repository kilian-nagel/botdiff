# BotDiff

Bot Discord qui suit des comptes League of Legends et poste un message dans un salon à la fin de chaque partie : champion, KDA, CS, dégâts, objets. Il signale aussi les montées et descentes de rang en Solo/Duo et les séries de victoires ou de défaites.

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
| `RIOT_REGION`      | `europe`    | Routage Account-V1 / Match-V5 (`europe`, `americas`, `asia`) |
| `RIOT_PLATFORM`    | `euw1`      | Serveur de jeu (`euw1`, `na1`, `kr`…)                        |
| `BOTDIFF_DATA_DIR` | `/app/data` | Dossier de la base SQLite                                    |

## Utilisation avec Docker

```bash
docker compose logs -f                     # logs
docker compose restart                     # redémarrer
git pull && docker compose up -d --build   # mettre à jour
```

La base SQLite est stockée dans le volume `botdiff_data`.

## Commandes

| Commande                      | Description                                                    |
| ----------------------------- | -------------------------------------------------------------- |
| `/setup_channel`              | Utilise le salon courant pour les alertes                      |
| `/add <riot_id> <tag>`        | Ajoute un joueur à suivre                                      |
| `/remove <riot_id> <tag>`     | Retire un joueur                                               |
| `/list`                       | Liste les joueurs suivis sur le serveur                        |
| `/profile <riot_id> <tag>`    | Rangs, moyennes sur les 10 dernières parties, champions joués  |
| `/history <riot_id> <tag>`    | 5 dernières parties                                            |
| `/test_alert <riot_id> <tag>` | Envoie l'alerte de la dernière partie, pour tester le rendu    |

## Fonctionnement

Toutes les 2 minutes, le bot récupère les derniers matchs de chaque joueur suivi (Match-V5) et les compare au dernier match déjà traité. Au premier passage, il enregistre seulement l'état actuel, sans envoyer d'alerte.

Si plusieurs joueurs suivis étaient dans la même partie, un seul message est envoyé. Les boutons des messages (Profil, Détails) continuent de fonctionner après un redémarrage du bot.

Les erreurs 429 de l'API Riot sont gérées en respectant le header `Retry-After`. Une erreur sur un joueur n'empêche pas le traitement des autres.

La clé API de développement Riot expire toutes les 24 h. Pour un usage permanent, il faut demander une clé personnelle ou de production.

## Structure

```
bot.py        bot Discord, commandes slash, boucle de suivi
riot_api.py   client asynchrone de l'API Riot
database.py   stockage SQLite (joueurs suivis, salon d'alerte)
embeds/       messages, images et boutons Discord
main.py       point d'entrée
tests/        tests pytest
```

## Développement

Lancer le bot sans Docker :

```bash
pip install -r requirements.txt
BOTDIFF_DATA_DIR=./data python main.py
```

Tests (hors ligne, l'API Riot, Discord et Data Dragon sont simulés) :

```bash
pip install -r requirements-dev.txt
pytest
```
