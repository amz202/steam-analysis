"""Shared helpers for the step scripts (imported, not run).

Single place for the developer/publisher placeholder rule, so steps 2, 3 and 3b clean the lists
identically. Scripts are run as `python scripts/0X_name.py`, so this module is importable by name.
"""

# Developer or publisher names that mean "unknown". Compared lower-cased and trimmed. Decided by the user.
PLACEHOLDER_NAMES = ("none", "n/a", "na", "-", "unknown", "tba", "tbd", "null")


def placeholder_sql_list():
    return ", ".join(f"'{p}'" for p in PLACEHOLDER_NAMES)


def blank_only_sql(col):
    """DuckDB expression: list column with blank strings removed (no placeholder rule)."""
    return f"COALESCE(list_filter({col}, lambda x: trim(x) <> ''), []::VARCHAR[])"


def clean_names_sql(col):
    """DuckDB expression: list column with blank strings and placeholder names removed."""
    return (f"COALESCE(list_filter({col}, lambda x: trim(x) <> '' AND lower(trim(x)) NOT IN "
            f"({placeholder_sql_list()})), []::VARCHAR[])")
