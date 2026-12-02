#!/bin/sh
set -e

# Démarré en root : on donne le volume de données à l'utilisateur botdiff
# (il a pu être créé par une ancienne image qui tournait en root),
# puis on lance le bot sans les droits root.
if [ "$(id -u)" = "0" ]; then
    chown -R botdiff:botdiff /app/data
    exec setpriv --reuid=botdiff --regid=botdiff --init-groups "$@"
fi

exec "$@"
