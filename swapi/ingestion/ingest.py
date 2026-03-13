import asyncio
import logging
from swapi.config import SWAPI_BASE_URL, RESOURCES
from swapi.ingestion.client import fetch_all
from swapi.storage.database import init_db, db_cursor

log = logging.getLogger(__name__)


def _id(url: str) -> int:
    return int(url.rstrip("/").split("/")[-1])


def _safe_id(url: str) -> int | None:
    try:
        return _id(url)
    except (ValueError, IndexError):
        return None


def _store_planets(cur, records):
    cur.executemany(
        "INSERT OR REPLACE INTO planets (id, name, climate, terrain, population, diameter, gravity, url) VALUES (?,?,?,?,?,?,?,?)",
        [(_id(r["url"]), r.get("name"), r.get("climate"), r.get("terrain"),
          r.get("population"), r.get("diameter"), r.get("gravity"), r["url"]) for r in records],
    )


def _store_species(cur, records):
    cur.executemany(
        "INSERT OR REPLACE INTO species (id, name, classification, designation, language, homeworld_id, url) VALUES (?,?,?,?,?,?,?)",
        [(_id(r["url"]), r.get("name"), r.get("classification"), r.get("designation"),
          r.get("language"), _safe_id(r["homeworld"]) if r.get("homeworld") else None, r["url"]) for r in records],
    )


def _store_starships(cur, records):
    cur.executemany(
        "INSERT OR REPLACE INTO starships (id, name, model, manufacturer, starship_class, hyperdrive_rating, max_atmosphering_speed, crew, passengers, url) VALUES (?,?,?,?,?,?,?,?,?,?)",
        [(_id(r["url"]), r.get("name"), r.get("model"), r.get("manufacturer"), r.get("starship_class"),
          r.get("hyperdrive_rating"), r.get("max_atmosphering_speed"), r.get("crew"), r.get("passengers"), r["url"]) for r in records],
    )


def _store_vehicles(cur, records):
    cur.executemany(
        "INSERT OR REPLACE INTO vehicles (id, name, model, manufacturer, vehicle_class, max_atmosphering_speed, crew, passengers, url) VALUES (?,?,?,?,?,?,?,?,?)",
        [(_id(r["url"]), r.get("name"), r.get("model"), r.get("manufacturer"), r.get("vehicle_class"),
          r.get("max_atmosphering_speed"), r.get("crew"), r.get("passengers"), r["url"]) for r in records],
    )


def _store_people(cur, records):
    cur.executemany(
        "INSERT OR REPLACE INTO people (id, name, birth_year, gender, height, mass, hair_color, eye_color, skin_color, homeworld_id, url) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [(_id(r["url"]), r.get("name"), r.get("birth_year"), r.get("gender"), r.get("height"),
          r.get("mass"), r.get("hair_color"), r.get("eye_color"), r.get("skin_color"),
          _safe_id(r["homeworld"]) if r.get("homeworld") else None, r["url"]) for r in records],
    )
    pilot_ships = [(pid, sid) for r in records for u in r.get("starships", [])
                   if (pid := _id(r["url"])) and (sid := _safe_id(u))]
    pilot_vehs = [(pid, vid) for r in records for u in r.get("vehicles", [])
                  if (pid := _id(r["url"])) and (vid := _safe_id(u))]
    person_sps = [(pid, spid) for r in records for u in r.get("species", [])
                  if (pid := _id(r["url"])) and (spid := _safe_id(u))]
    cur.executemany("INSERT OR IGNORE INTO pilot_starships VALUES (?,?)", pilot_ships)
    cur.executemany("INSERT OR IGNORE INTO pilot_vehicles VALUES (?,?)", pilot_vehs)
    cur.executemany("INSERT OR IGNORE INTO person_species VALUES (?,?)", person_sps)


def _store_films(cur, records):
    cur.executemany(
        "INSERT OR REPLACE INTO films (id, title, episode_id, director, producer, release_date, opening_crawl, url) VALUES (?,?,?,?,?,?,?,?)",
        [(_id(r["url"]), r.get("title"), r.get("episode_id"), r.get("director"),
          r.get("producer"), r.get("release_date"), r.get("opening_crawl"), r["url"]) for r in records],
    )
    chars = [(fid, pid) for r in records for u in r.get("characters", [])
             if (fid := _id(r["url"])) and (pid := _safe_id(u))]
    planets = [(fid, plid) for r in records for u in r.get("planets", [])
               if (fid := _id(r["url"])) and (plid := _safe_id(u))]
    ships = [(fid, sid) for r in records for u in r.get("starships", [])
             if (fid := _id(r["url"])) and (sid := _safe_id(u))]
    vehs = [(fid, vid) for r in records for u in r.get("vehicles", [])
            if (fid := _id(r["url"])) and (vid := _safe_id(u))]
    sps = [(fid, spid) for r in records for u in r.get("species", [])
           if (fid := _id(r["url"])) and (spid := _safe_id(u))]
    cur.executemany("INSERT OR IGNORE INTO film_characters VALUES (?,?)", chars)
    cur.executemany("INSERT OR IGNORE INTO film_planets VALUES (?,?)", planets)
    cur.executemany("INSERT OR IGNORE INTO film_starships VALUES (?,?)", ships)
    cur.executemany("INSERT OR IGNORE INTO film_vehicles VALUES (?,?)", vehs)
    cur.executemany("INSERT OR IGNORE INTO film_species VALUES (?,?)", sps)


STORE = {
    "planets":   _store_planets,
    "species":   _store_species,
    "starships": _store_starships,
    "vehicles":  _store_vehicles,
    "people":    _store_people,
    "films":     _store_films,
}


def run(verbose: bool = True):
    logging.basicConfig(
        level=logging.INFO if verbose else logging.WARNING,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )
    log.info("Initialising database...")
    init_db()

    log.info("Fetching all resources in parallel from SWAPI...")
    fetched = asyncio.run(fetch_all(SWAPI_BASE_URL, RESOURCES))

    log.info("Storing data...")
    with db_cursor() as cur:
        for resource in RESOURCES:
            if resource in fetched:
                STORE[resource](cur, fetched[resource])
                log.info("  ✓ %-12s %d rows", resource, len(fetched[resource]))

    log.info("Ingestion complete.")


#! | Function | Question it answers |
#! |---------- | -------------------|
#! | `films_for_character` | Which films is Luke in ? |
#! | `characters_in_film` | Who is in A New Hope? |
#! | `homeworld_of_character` | What is Luke's homeworld? |
#! | `characters_from_planet` | Who is from Tatooine? |
#! | `starships_piloted_by` | What ships does Han pilot? |
#! | `vehicles_piloted_by` | What vehicles does Luke pilot? |
#! | `search` | Find anything in any table |
#! | `list_all` | Show everything in a table |
#! | `run_sql` | Run any complex SQL query |
