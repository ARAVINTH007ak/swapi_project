from typing import List
from swapi.storage.database import db_cursor


def _like(value: str) -> str:  # ! %lower%
    return f"%{value.lower()}%"


def films_for_character(name: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute("""
            SELECT f.title, f.episode_id, f.release_date, f.director
            FROM films f
            JOIN film_characters fc ON fc.film_id = f.id
            JOIN people p ON p.id = fc.person_id
            WHERE LOWER(p.name) LIKE ?
            ORDER BY f.episode_id
        """, (_like(name),))
        return [dict(r) for r in cur.fetchall()]


def characters_in_film(title: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute("""
            SELECT p.name, p.birth_year, p.gender
            FROM people p
            JOIN film_characters fc ON fc.person_id = p.id
            JOIN films f ON f.id = fc.film_id
            WHERE LOWER(f.title) LIKE ?
            ORDER BY p.name
        """, (_like(title),))
        return [dict(r) for r in cur.fetchall()]


def homeworld_of_character(name: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute("""
            SELECT p.name AS character, pl.name, pl.climate, pl.terrain, pl.population
            FROM planets pl
            JOIN people p ON p.homeworld_id = pl.id
            WHERE LOWER(p.name) LIKE ?
            ORDER BY p.name
        """, (_like(name),))
        return [dict(r) for r in cur.fetchall()]


def characters_from_planet(planet: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute("""
            SELECT p.name, p.birth_year, p.gender
            FROM people p
            JOIN planets pl ON pl.id = p.homeworld_id
            WHERE LOWER(pl.name) LIKE ?
            ORDER BY p.name
        """, (_like(planet),))
        return [dict(r) for r in cur.fetchall()]


def starships_piloted_by(name: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute("""
            SELECT s.name, s.model, s.starship_class, s.manufacturer
            FROM starships s
            JOIN pilot_starships ps ON ps.starship_id = s.id
            JOIN people p ON p.id = ps.person_id
            WHERE LOWER(p.name) LIKE ?
            ORDER BY s.name
        """, (_like(name),))
        return [dict(r) for r in cur.fetchall()]


def vehicles_piloted_by(name: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute("""
            SELECT v.name, v.model, v.vehicle_class
            FROM vehicles v
            JOIN pilot_vehicles pv ON pv.vehicle_id = v.id
            JOIN people p ON p.id = pv.person_id
            WHERE LOWER(p.name) LIKE ?
            ORDER BY v.name
        """, (_like(name),))
        return [dict(r) for r in cur.fetchall()]


def search(resource: str, term: str) -> List[dict]:
    queries = {
        "people":    ("SELECT name, birth_year, gender FROM people WHERE LOWER(name) LIKE ? ORDER BY name", ["name", "birth_year", "gender"]),
        "films":     ("SELECT title, episode_id, director, release_date FROM films WHERE LOWER(title) LIKE ? ORDER BY episode_id", ["title", "episode_id", "director", "release_date"]),
        "planets":   ("SELECT name, climate, terrain, population FROM planets WHERE LOWER(name) LIKE ? ORDER BY name", ["name", "climate", "terrain", "population"]),
        "starships": ("SELECT name, model, starship_class FROM starships WHERE LOWER(name) LIKE ? ORDER BY name", ["name", "model", "starship_class"]),
        "vehicles":  ("SELECT name, model, vehicle_class FROM vehicles WHERE LOWER(name) LIKE ? ORDER BY name", ["name", "model", "vehicle_class"]),
        "species":   ("SELECT name, classification, language FROM species WHERE LOWER(name) LIKE ? ORDER BY name", ["name", "classification", "language"]),
    }
    if resource not in queries:
        raise ValueError(
            f"Unknown resource '{resource}'. Choose from: {', '.join(queries)}")
    sql, _ = queries[resource]
    with db_cursor() as cur:
        cur.execute(sql, (_like(term),))
        return [dict(r) for r in cur.fetchall()]


def list_all(resource: str) -> List[dict]:
    return search(resource, "")


def run_sql(sql: str) -> List[dict]:
    with db_cursor() as cur:
        cur.execute(sql)
        return [dict(r) for r in cur.fetchall()]
