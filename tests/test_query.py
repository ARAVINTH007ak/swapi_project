import pytest
import swapi.storage.database as db_mod
from swapi.storage.database import init_db, db_cursor
import swapi.query.engine as engine


@pytest.fixture(autouse=True)
def seeded_db(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setattr(db_mod, "DB_PATH", path)
    init_db(path)

    with db_cursor(path) as cur:
        cur.execute(
            "INSERT INTO planets (id, name, climate, terrain, url) VALUES (1, 'Tatooine', 'arid', 'desert', 'https://p/1/')")
        cur.execute("INSERT INTO people (id, name, birth_year, gender, homeworld_id, url) VALUES (1, 'Luke Skywalker', '19BBY', 'male', 1, 'https://pp/1/')")
        cur.execute("INSERT INTO people (id, name, birth_year, gender, homeworld_id, url) VALUES (5, 'Leia Organa', '19BBY', 'female', 1, 'https://pp/5/')")
        cur.execute(
            "INSERT INTO films (id, title, episode_id, director, url) VALUES (4, 'A New Hope', 4, 'George Lucas', 'https://f/4/')")
        cur.execute(
            "INSERT INTO films (id, title, episode_id, director, url) VALUES (5, 'The Empire Strikes Back', 5, 'Irvin Kershner', 'https://f/5/')")
        cur.execute("INSERT INTO starships (id, name, model, starship_class, url) VALUES (10, 'Millennium Falcon', 'YT-1300', 'Light freighter', 'https://s/10/')")
        cur.execute("INSERT INTO film_characters VALUES (4, 1)")
        cur.execute("INSERT INTO film_characters VALUES (5, 1)")
        cur.execute("INSERT INTO film_characters VALUES (4, 5)")
        cur.execute("INSERT INTO pilot_starships VALUES (1, 10)")


def test_films_for_character():
    assert len(engine.films_for_character("Luke Skywalker")) == 2


def test_films_for_character_fuzzy():
    assert len(engine.films_for_character("luke")) == 2


def test_characters_in_film():
    names = [r["name"] for r in engine.characters_in_film("New Hope")]
    assert "Luke Skywalker" in names
    assert "Leia Organa" in names


def test_homeworld_of_character():
    result = engine.homeworld_of_character("Luke Skywalker")
    assert len(result) == 1
    assert result[0]["name"] == "Tatooine"
    assert result[0]["character"] == "Luke Skywalker"


def test_characters_from_planet():
    names = [r["name"] for r in engine.characters_from_planet("Tatooine")]
    assert "Luke Skywalker" in names
    assert "Leia Organa" in names


def test_starships_piloted_by():
    results = engine.starships_piloted_by("Luke Skywalker")
    assert results[0]["name"] == "Millennium Falcon"


def test_no_results_returns_empty():
    assert engine.films_for_character("Nobody") == []


def test_list_all():
    assert len(engine.list_all("people")) == 2


def test_search():
    results = engine.search("people", "luke")
    assert results[0]["name"] == "Luke Skywalker"


def test_invalid_resource():
    with pytest.raises(ValueError):
        engine.list_all("lightsabers")