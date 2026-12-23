import re

# A section starts like: ### gold_route_daily (`workspace.fmi.gold_route_daily`)
HEADING = re.compile(r"^### (\w+) \(`([\w.]+)`\)")


def parse_dictionary(md: str) -> dict:
    """Read docs/data_dictionary.md into {full_table_name: {"description", "columns"}}.

    description: every text line of the section that is not part of the column table,
                 so notes after the table (like "never average on_time_pct") are kept.
    columns:     {column: meaning} from the | Column | Type | Meaning | table.
    """
    tables, current = {}, None
    for line in md.splitlines():
        line = line.strip()
        heading = HEADING.match(line)
        if heading:
            current = {"description": [], "columns": {}}
            tables[heading.group(2)] = current
        elif line.startswith("#"):
            # Any other heading ends the table section.
            current = None
        elif current is None or not line:
            continue
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            # Skip the header row and the |---| separator row.
            if cells[0] in ("Column", "") or set(cells[0]) <= {"-"}:
                continue
            current["columns"][cells[0]] = _plain(cells[-1])
        else:
            current["description"].append(_plain(line))
    for t in tables.values():
        t["description"] = " ".join(t["description"])
    return tables


def comment_sql(table: str, doc: dict) -> list:
    """SQL statements that write the table and column descriptions to Unity Catalog."""
    statements = [f"COMMENT ON TABLE {table} IS {_sql_string(doc['description'])}"]
    for column, meaning in doc["columns"].items():
        statements.append(
            f"ALTER TABLE {table} ALTER COLUMN {column} COMMENT {_sql_string(meaning)}"
        )
    return statements


def _plain(text: str) -> str:
    # Backticks are Markdown formatting, not part of the description.
    return text.replace("`", "")


def _sql_string(text: str) -> str:
    # "Train's" would end the SQL string early, so escape quotes (and backslashes first).
    return "'" + text.replace("\\", "\\\\").replace("'", "\\'") + "'"
