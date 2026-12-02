from __future__ import annotations

import sqlite3

from database import Database

from .conftest import GUILD_ID, PA


def test_add_player_et_doublon(db: Database) -> None:
    assert db.add_player("Alice", "EUW", PA, GUILD_ID) is True
    assert db.add_player("Alice", "EUW", PA, GUILD_ID) is False
    # Même joueur sur un autre serveur : autorisé.
    assert db.add_player("Alice", "EUW", PA, GUILD_ID + 1) is True
    assert len(db.get_all_players()) == 2


def test_remove_player_insensible_a_la_casse(db: Database) -> None:
    db.add_player("Alice", "EUW", PA, GUILD_ID)
    assert db.remove_player("alice", "euw", GUILD_ID) is True
    assert db.remove_player("Alice", "EUW", GUILD_ID) is False
    assert db.list_players(GUILD_ID) == []


def test_mises_a_jour_joueur(db: Database) -> None:
    db.add_player("Alice", "EUW", PA, GUILD_ID)
    db.update_last_match_id(PA, GUILD_ID, "EUW1_1")
    db.update_streak(PA, GUILD_ID, -3)
    db.update_rank(PA, GUILD_ID, "GOLD", "II")

    (player,) = db.list_players(GUILD_ID)
    assert player.last_match_id == "EUW1_1"
    assert player.streak == -3
    assert (player.solo_tier, player.solo_rank) == ("GOLD", "II")
    assert db.get_last_match_id(PA, GUILD_ID) == "EUW1_1"


def test_salon_d_alerte_upsert(db: Database) -> None:
    assert db.get_channel(GUILD_ID) is None
    db.set_channel(GUILD_ID, 10)
    db.set_channel(GUILD_ID, 11)
    assert db.get_channel(GUILD_ID) == 11


def test_migration_ancienne_base(tmp_path) -> None:
    """Une base créée sans les colonnes streak/solo_* est migrée à l'ouverture."""
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE tracked_players (riot_id TEXT NOT NULL, tag TEXT NOT NULL, puuid TEXT NOT NULL,"
        " guild_id INTEGER NOT NULL, last_match_id TEXT, PRIMARY KEY (puuid, guild_id))"
    )
    conn.execute("INSERT INTO tracked_players VALUES ('Alice', 'EUW', ?, ?, 'EUW1_1')", (PA, GUILD_ID))
    conn.commit()
    conn.close()

    database = Database(path)
    (player,) = database.list_players(GUILD_ID)
    assert player.streak == 0
    assert player.solo_tier is None
    database.close()


def test_cree_le_dossier_parent(tmp_path) -> None:
    database = Database(tmp_path / "sous" / "dossier" / "botdiff.db")
    assert (tmp_path / "sous" / "dossier" / "botdiff.db").exists()
    database.close()
