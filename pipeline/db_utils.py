# Small SQLite helpers used by the WhoBoughtWhat? CSV import script.
import csv
import sqlite3
from pathlib import Path


# Open a SQLite connection and ensure foreign-key checks are enabled.
# Needed function to create the connection. 
def create_connection(db_file):
    connection = sqlite3.connect(Path(db_file))
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# Run a read-only query and return all result rows.
def db_query(conn, query):
    return conn.execute(query).fetchall()


# Return column names for a table using SQLite schema metadata.
def db_getinfo(conn, table_name):
    _validate_identifier(table_name)
    return [row[1] for row in conn.execute(f'PRAGMA table_info("{table_name}")')]


# Validate table and column names because SQL identifiers cannot use placeholders.
def _validate_identifier(identifier):
    if not identifier.replace("_", "").isalnum():
        raise ValueError(f"Unsafe SQL identifier: {identifier!r}")


# Import a CSV file into an existing table and return the number of rows loaded.
# Validate the CSV headers before modifying the table, convert empty fields to
# SQL NULL, and replace existing rows to prevent duplicates on subsequent runs.
def loadcsv(conn, file_name, table_name):
    with open(file_name, newline="", encoding="utf-8-sig") as csv_file:
        csv_reader = csv.DictReader(csv_file)
        csv_columns = csv_reader.fieldnames
        table_columns = db_getinfo(conn, table_name)

        if csv_columns != table_columns:
            raise ValueError(
                f"CSV columns do not match the {table_name} table."
            )

        column_names = ", ".join(csv_columns)
        placeholders = ", ".join(["?"] * len(csv_columns))

        insert_sql = (
            f"INSERT INTO {table_name} ({column_names}) "
            f"VALUES ({placeholders})"
        )

        values = []

        for row in csv_reader:
            row_values = []

            for column in csv_columns:
                value = row[column]
                row_values.append(None if value == "" else value)

            values.append(row_values)

        conn.execute(f"DELETE FROM {table_name}")
        conn.executemany(insert_sql, values)

        return len(values)
