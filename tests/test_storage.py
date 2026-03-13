import pytest
from swapi.storage.database import init_db, db_cursor


@pytest.fixture()
def db(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    import swapi.storage.database as mod
    monkeypatch.setattr(mod, "DB_PATH", path)
    init_db(path)
    return path


def test_schema_creates_core_tables(db):
    with db_cursor(db) as cur:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cur.fetchall()}
    assert {"people", "films", "planets", "starships", "vehicles", "species"}.issubset(tables)


def test_schema_creates_junction_tables(db):
    with db_cursor(db) as cur:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = {r[0] for r in cur.fetchall()}
    assert {"film_characters", "pilot_starships", "person_species"}.issubset(tables)


def test_insert_planet(db):
    with db_cursor(db) as cur:
        cur.execute("INSERT INTO planets (id, name, url) VALUES (1, 'Tatooine', 'https://p/1/')")
    with db_cursor(db) as cur:
        cur.execute("SELECT name FROM planets WHERE id=1")
        assert cur.fetchone()["name"] == "Tatooine"
