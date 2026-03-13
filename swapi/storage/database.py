import sqlite3
from contextlib import contextmanager
from swapi.config import DB_PATH


def get_connection(path=None):
    conn = sqlite3.connect(path or DB_PATH) #! Connecting to SqLite database
    conn.row_factory = sqlite3.Row #! Makes querry results like a dict rows
    conn.execute("PRAGMA foreign_keys = ON") #! Enables foreign key rules in SQLite.
    return conn


@contextmanager
def db_cursor(path=None):
    conn = get_connection(path) #! Open database 
    try:
        cur = conn.cursor() #! create cursor to run SQL Querries 
        yield cur  #! gives the cursor to the code inside the with block.
        conn.commit()
    except Exception:
        conn.rollback() #! Roolsback if there is error
        raise
    finally:
        conn.close() #! close the connection


def init_db(path=None):
    with db_cursor(path) as cur:
        cur.executescript(SCHEMA)


SCHEMA = """
CREATE TABLE IF NOT EXISTS planets (
    id         INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    climate    TEXT,
    terrain    TEXT,
    population TEXT,
    diameter   TEXT,
    gravity    TEXT,
    url        TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS species (
    id             INTEGER PRIMARY KEY,
    name           TEXT NOT NULL,
    classification TEXT,
    designation    TEXT,
    language       TEXT,
    homeworld_id   INTEGER REFERENCES planets(id),
    url            TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS starships (
    id                     INTEGER PRIMARY KEY,
    name                   TEXT NOT NULL,
    model                  TEXT,
    manufacturer           TEXT,
    starship_class         TEXT,
    hyperdrive_rating      TEXT,
    max_atmosphering_speed TEXT,
    crew                   TEXT,
    passengers             TEXT,
    url                    TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS vehicles (
    id                     INTEGER PRIMARY KEY,
    name                   TEXT NOT NULL,
    model                  TEXT,
    manufacturer           TEXT,
    vehicle_class          TEXT,
    max_atmosphering_speed TEXT,
    crew                   TEXT,
    passengers             TEXT,
    url                    TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS people (
    id           INTEGER PRIMARY KEY,
    name         TEXT NOT NULL,
    birth_year   TEXT,
    gender       TEXT,
    height       TEXT,
    mass         TEXT,
    hair_color   TEXT,
    eye_color    TEXT,
    skin_color   TEXT,
    homeworld_id INTEGER REFERENCES planets(id),
    url          TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS films (
    id            INTEGER PRIMARY KEY,
    title         TEXT NOT NULL,
    episode_id    INTEGER,
    director      TEXT,
    producer      TEXT,
    release_date  TEXT,
    opening_crawl TEXT,
    url           TEXT UNIQUE
);

CREATE TABLE IF NOT EXISTS film_characters (
    film_id   INTEGER REFERENCES films(id),
    person_id INTEGER REFERENCES people(id),
    PRIMARY KEY (film_id, person_id)
);

CREATE TABLE IF NOT EXISTS film_planets (
    film_id   INTEGER REFERENCES films(id),
    planet_id INTEGER REFERENCES planets(id),
    PRIMARY KEY (film_id, planet_id)
);

CREATE TABLE IF NOT EXISTS film_starships (
    film_id     INTEGER REFERENCES films(id),
    starship_id INTEGER REFERENCES starships(id),
    PRIMARY KEY (film_id, starship_id)
);

CREATE TABLE IF NOT EXISTS film_vehicles (
    film_id    INTEGER REFERENCES films(id),
    vehicle_id INTEGER REFERENCES vehicles(id),
    PRIMARY KEY (film_id, vehicle_id)
);

CREATE TABLE IF NOT EXISTS film_species (
    film_id    INTEGER REFERENCES films(id),
    species_id INTEGER REFERENCES species(id),
    PRIMARY KEY (film_id, species_id)
);

CREATE TABLE IF NOT EXISTS pilot_starships (
    person_id   INTEGER REFERENCES people(id),
    starship_id INTEGER REFERENCES starships(id),
    PRIMARY KEY (person_id, starship_id)
);

CREATE TABLE IF NOT EXISTS pilot_vehicles (
    person_id  INTEGER REFERENCES people(id),
    vehicle_id INTEGER REFERENCES vehicles(id),
    PRIMARY KEY (person_id, vehicle_id)
);

CREATE TABLE IF NOT EXISTS person_species (
    person_id  INTEGER REFERENCES people(id),
    species_id INTEGER REFERENCES species(id),
    PRIMARY KEY (person_id, species_id)
);
"""
