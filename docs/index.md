---
hide:
  - navigation
---

# BotDiff

**Le bot Discord qui suit les parties League of Legends de vos amis.**

À la fin de chaque partie, BotDiff poste une alerte dans un salon de votre serveur : champion, KDA, CS, dégâts, objets et LP gagnés ou perdus. Il annonce les montées et descentes de rang, les séries de victoires ou de défaites, repère les tilts, raconte la session de chacun quand il arrête de jouer, tient un classement de la semaine et suit les objectifs de rang.

<p align="center"><img src="images/alerte.png" alt="Alerte de fin de partie" width="560"></p>

## Ce que fait BotDiff

<div class="grid" markdown>

<figure markdown>
![Profil d'un joueur](images/profile.png)
<figcaption><code>/profile</code> : rangs, moyennes, champions favoris</figcaption>
</figure>

<figure markdown>
![Historique](images/history.png)
<figcaption><code>/history</code> : les 5 dernières parties</figcaption>
</figure>

<figure markdown>
![Classement de la semaine](images/leaderboard.png)
<figcaption><code>/leaderboard</code> : le classement de la semaine</figcaption>
</figure>

<figure markdown>
![Objectifs de rang](images/goals.png)
<figcaption><code>/goal</code> : se fixer un objectif de rang</figcaption>
</figure>

<figure markdown>
![Changement de rang](images/rang.png)
<figcaption>Annonce des changements de rang</figcaption>
</figure>

<figure markdown>
![Récap de session](images/session.png)
<figcaption>Récap de session quand un joueur s'arrête</figcaption>
</figure>

<figure markdown>
![Alerte tilt](images/tilt.png)
<figcaption>Alerte tilt après une mauvaise série</figcaption>
</figure>

<figure markdown>
![Détails d'une partie](images/details.png)
<figcaption>Bouton 📊 Détails sous chaque alerte</figcaption>
</figure>

</div>

## Démarrer en 2 commandes

Une fois le bot sur votre serveur :

1. Dans le salon où vous voulez les alertes, tapez **`/setup_channel`** (il faut la permission « Gérer le serveur »).
2. Ajoutez chaque joueur à suivre avec **`/add`**, par exemple `/add riot_id:Faker tag:T1`.

C'est tout : la prochaine partie terminée d'un joueur suivi apparaîtra dans le salon.

!!! tip "Slash ou `$`, au choix"
    Toutes les commandes marchent en slash (`/history`) ou avec le préfixe `$`, comme Mudae (`$history Faker#T1`).
    Le bot parle français ou anglais : `/language`.

## Pour aller plus loin

- [**Commandes**](commandes.md) : chaque commande en détail, et comment écrire les arguments avec `$`.
- [**Fonctionnement**](fonctionnement.md) : alertes, rangs, tilt, récap de session, classement, objectifs.
- [**Héberger le bot**](installation.md) : installer votre propre BotDiff avec Docker.
