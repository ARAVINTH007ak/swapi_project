import json
import csv
import io
from typing import List


def as_table(rows: List[dict]) -> str:
    if not rows:
        return "  (no results)"
    keys = list(rows[0].keys())
    widths = {k: max(len(k), max(len(str(r.get(k) or "")) for r in rows)) for k in keys}
    sep = "+" + "+".join("-" * (widths[k] + 2) for k in keys) + "+"
    fmt = "|" + "|".join(f" {{:<{widths[k]}}} " for k in keys) + "|"
    lines = [sep, fmt.format(*[k.upper() for k in keys]), sep]
    for row in rows:
        lines.append(fmt.format(*[str(row.get(k) or "") for k in keys]))
    lines += [sep, f"  {len(rows)} row(s)"]
    return "\n".join(lines)


def as_json(rows: List[dict]) -> str:
    return json.dumps(rows, indent=2)


def as_csv(rows: List[dict]) -> str:
    if not rows:
        return ""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def format_output(rows: List[dict], fmt: str = "table") -> str:
    if fmt == "json":
        return as_json(rows)
    if fmt == "csv":
        return as_csv(rows)
    return as_table(rows)
