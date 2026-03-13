import argparse
import sys
from swapi.utils.formatters import format_output
import swapi


def build_parser():
    fmt_parent = argparse.ArgumentParser(add_help=False) #! To handel commad line arguments
    fmt_parent.add_argument(
        "--format", choices=["table", "json", "csv"], default="table")

    parser = argparse.ArgumentParser(
        prog="swapi",
        description="Query the Star Wars universe from a local database.",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog="""
Examples:
  python cli.py ingest
  python cli.py films "Luke Skywalker" --format json
  python cli.py characters "A New Hope"
  python cli.py homeworld "Luke Skywalker"
  python cli.py from-planet "Tatooine" --format csv
  python cli.py starships "Han Solo"
  python cli.py search people "darth"
  python cli.py list films
  python cli.py sql "SELECT name FROM people WHERE gender='female'"
""",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser(
        "ingest", help="Fetch all data from SWAPI and store locally")

    sub.add_parser("films", parents=[
                   fmt_parent], help="Films a character appears in").add_argument("character")
    sub.add_parser("characters", parents=[
                   fmt_parent], help="Characters in a film").add_argument("film")
    sub.add_parser("homeworld", parents=[
                   fmt_parent], help="Homeworld of a character").add_argument("character")
    sub.add_parser("from-planet", parents=[fmt_parent],
                   help="Characters from a planet").add_argument("planet")
    sub.add_parser("starships", parents=[
                   fmt_parent], help="Starships piloted by a character").add_argument("character")
    sub.add_parser("vehicles", parents=[
                   fmt_parent], help="Vehicles piloted by a character").add_argument("character")

    search_cmd = sub.add_parser(
        "search", parents=[fmt_parent], help="Search within a resource")
    search_cmd.add_argument("resource", choices=[
                            "people", "films", "planets", "starships", "vehicles", "species"])
    search_cmd.add_argument("term")

    list_cmd = sub.add_parser(
        "list", parents=[fmt_parent], help="List all records for a resource")
    list_cmd.add_argument("resource", choices=[
                          "people", "films", "planets", "starships", "vehicles", "species"])

    sql_cmd = sub.add_parser(
        "sql", parents=[fmt_parent], help="Run a raw SQL query")
    sql_cmd.add_argument("query")

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    

    if args.command == "ingest":
        from swapi.ingestion.ingest import run
        run()
        return

    fmt = args.format

    try:
        if args.command == "films":
            rows = swapi.films_for_character(args.character)
        elif args.command == "characters":
            rows = swapi.characters_in_film(args.film)
        elif args.command == "homeworld":
            rows = swapi.homeworld_of_character(args.character)
        elif args.command == "from-planet":
            rows = swapi.characters_from_planet(args.planet)
        elif args.command == "starships":
            rows = swapi.starships_piloted_by(args.character)
        elif args.command == "vehicles":
            rows = swapi.vehicles_piloted_by(args.character)
        elif args.command == "search":
            rows = swapi.search(args.resource, args.term)
        elif args.command == "list":
            rows = swapi.list_all(args.resource)
        elif args.command == "sql":
            rows = swapi.run_sql(args.query)

        if not rows:
            print("  (no results)")
            sys.exit(1)

        print(format_output(rows, fmt))

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()