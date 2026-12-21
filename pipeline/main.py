# Execution file for selecting and triggering the CSV import pipeline.
from csv_import import (
    CUSTOMER_OFFER_REDEMPTIONS,
    CUSTOMER_OFFER_REWARDS,
    CUSTOMER_OFFERS,
    OFFER_REWARDS,
    csv_import_pipeline,
)


# Run every import by default. Change CSV_IMPORT_TO_RUN to any one of the four
# CSV import configurations when only that import should run.
ALL = "all"
CSV_IMPORT_TO_RUN = ALL


# Trigger all imports or only the import selected above.
def main():
    if CSV_IMPORT_TO_RUN == ALL:
        # These explicit calls make the full pipeline order easy to read.
        csv_import_pipeline(OFFER_REWARDS)
        csv_import_pipeline(CUSTOMER_OFFERS)
        csv_import_pipeline(CUSTOMER_OFFER_REWARDS)
        csv_import_pipeline(CUSTOMER_OFFER_REDEMPTIONS)
    else:
        csv_import_pipeline(CSV_IMPORT_TO_RUN)


if __name__ == "__main__":
    main()
