<p align="center"><img src="docs/images/avatar.png" alt="BotDiff" width="120"></p>

# BotDiff

Bot Discord qui suit des comptes League of Legends. Il prévient quand un joueur lance une partie, et à la fin de chaque partie, il poste une alerte dans un salon : champion, KDA, CS, dégâts, objets et LP gagnés ou perdus. Il annonce aussi les changements de rang, les séries de victoires ou de défaites et les tilts, raconte la session de chacun quand il arrête de jouer, tient un classement de la semaine des joueurs suivis et suit les objectifs de rang de chacun.

**[➕ Ajouter BotDiff à ton serveur Discord](https://discord.com/oauth2/authorize?client_id=1483480810429485146&permissions=2147503104&integration_type=0&scope=bot+applications.commands)** · [📖 Documentation](https://obitw.github.io/botdiff/)

Les commandes marchent en slash (`/history`) ou avec le préfixe `$`, comme Mudae (`$history Faker#T1`). Le bot parle français ou anglais (`/language`).

## Aperçu

<p align="center"><img src="docs/images/alerte.png" alt="Alerte de fin de partie" width="560"></p>

<table>
  <tr>
    <td align="center"><img src="docs/images/profile.png" alt="/profile"><br><code>/profile</code></td>
    <td align="center"><img src="docs/images/history.png" alt="/history"><br><code>/history</code></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/images/leaderboard.png" alt="/leaderboard"><br><code>/leaderboard</code></td>
    <td align="center"><img src="docs/images/goals.png" alt="/goals"><br><code>/goals</code></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/images/details.png" alt="Bouton Détails"><br>Bouton 📊 Détails</td>
    <td align="center"><img src="docs/images/rang.png" alt="Changement de rang"><br>Changement de rang</td>
  </tr>
  <tr>
    <td align="center"><img src="docs/images/session.png" alt="Récap de session"><br>Récap de session</td>
    <td align="center"><img src="docs/images/tilt.png" alt="Alerte tilt"><br>Alerte tilt</td>
  </tr>
</table>

<sub>Rendus générés par le code du bot avec des joueurs fictifs (<code>python -m tools.apercus</code>).</sub>

## Démarrage rapide

Le plus simple : [inviter le bot](https://discord.com/oauth2/authorize?client_id=1483480810429485146&permissions=2147503104&integration_type=0&scope=bot+applications.commands), puis `/setup_channel` dans le salon des alertes et `/add Faker T1` pour chaque joueur à suivre.

Pour héberger ta propre instance :

```bash
cp .env.example .env   # renseigner DISCORD_TOKEN et RIOT_API_KEY
docker compose up -d
```

Puis, sur Discord : `/setup_channel` dans le salon des alertes, et `/add Faker T1` pour chaque joueur à suivre.

## Commandes

| Slash | Avec `$` | À quoi ça sert |
| --- | --- | --- |
| `/add` | `$add Faker#T1` | Suivre un joueur |
| `/remove` | `$remove Faker` | Ne plus suivre un joueur |
| `/list` | `$list` | Liste des joueurs suivis |
| `/link` | `$link Faker` | Lier un compte suivi à un membre Discord |
| `/unlink` | `$unlink Faker` | Retirer cette liaison |
| `/history` | `$history` | 5 dernières parties (sans pseudo : ton compte lié) |
| `/profile` | `$profile` | Rangs, moyennes, champions favoris |
| `/champion` | `$champion Ahri` | Tes stats sur un champion face à la moyenne de ton rang (lolalytics) |
| `/leaderboard` | `$leaderboard last week` | Classement de la semaine |
| `/goal` | `$goal set platinum IV 31/12` | Objectifs de rang : se fixer, voir (`show`), tout le serveur (`all`), abandonner (`remove`) |
| `/setup_channel` 🔒 | `$setup_channel` | Choisir le salon des alertes |
| `/language` 🔒 | `$language en` | Langue du bot sur le serveur |
| `/test_alert` 🔒 | `$test_alert Faker#T1 session` | Tester le rendu d'une alerte (fin de partie ou récap de session) |

🔒 : réservé aux membres qui ont la permission « Gérer le serveur ». **Toutes** les commandes marchent avec `$`.

## Documentation

📖 **Documentation en ligne : https://obitw.github.io/botdiff/**

- [Commandes](docs/commandes.md) : chaque commande en détail, et comment écrire les arguments avec `$`
- [Fonctionnement](docs/fonctionnement.md) : alertes, rangs, tilt, récap de session, classement, objectifs de rang, comptes liés, langue
- [Installation et déploiement](docs/installation.md) : configuration, Docker, CI/CD, secrets, annonces #github
- [Développement](docs/developpement.md) : architecture, tests, ajouter une commande, traductions, migrations, contribuer
