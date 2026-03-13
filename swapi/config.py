from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DB_PATH = BASE_DIR / "swapi.db"
SWAPI_BASE_URL = "https://swapi.info/api"
RESOURCES = ["planets", "species", "starships", "vehicles", "people", "films"]