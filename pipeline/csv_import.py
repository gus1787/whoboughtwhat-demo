# Definition of the reusable, single-file CSV import pipeline.
from pathlib import Path

import db_utils


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "whoboughtwhat.db"
DEFAULT_CSV_DIRECTORY = PROJECT_ROOT / "data"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


# Store the parameters needed to load one CSV file into one database table.
class CSVImport:
    # Save the CSV filename and destination table for one import.
    def __init__(self, csv_filename, table_name):
        self.csv_filename = csv_filename
        self.table_name = table_name


# Each constant is a complete import configuration. An execution file can set
# its pipeline variable equal to any one of these configurations.
OFFER_REWARDS = CSVImport(
    csv_filename="offer_rewards.csv",
    table_name="offer_rewards",
)

CUSTOMER_OFFERS = CSVImport(
    csv_filename="customer_offers.csv",
    table_name="customer_offers",
)

CUSTOMER_OFFER_REWARDS = CSVImport(
    csv_filename="customer_offer_rewards.csv",
    table_name="customer_offer_rewards",
)

CUSTOMER_OFFER_REDEMPTIONS = CSVImport(
    csv_filename="customer_offer_redemptions.csv",
    table_name="customer_offer_redemptions",
)


# Run one CSV import and return the number of imported rows. Each call opens its
# own SQLite connection, imports only the selected CSV, and closes the connection
# whether the operation succeeds or fails. This makes the pipeline self-contained
# and safe to call from different execution files.
def csv_import_pipeline(
    csv_import,
    database_path=DEFAULT_DATABASE_PATH,
    csv_directory=DEFAULT_CSV_DIRECTORY,
):
    csv_path = csv_directory / csv_import.csv_filename

    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    print(f"Starting import: {csv_path.name} -> {csv_import.table_name}")

    # The context manager commits on success, rolls back on failure, and the
    # explicit close guarantees that this pipeline does not leak its resource.
    connection = db_utils.create_connection(database_path)
    try:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        with connection:
            imported_rows = db_utils.loadcsv(
                connection,
                file_name=csv_path,
                table_name=csv_import.table_name,
            )
    except Exception as error:
        print(f"Import failed for {csv_import.table_name}: {error}")
        raise
    finally:
        connection.close()

    print(f"Completed import: {imported_rows:,} rows")
    return imported_rows
