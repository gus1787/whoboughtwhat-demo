"""Generate the small, static data bundle used by the GitHub Pages dashboard."""

import json
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATABASE = ROOT / "whoboughtwhat.db"
OUTPUT = ROOT / "docs" / "dashboard-data.js"
SQL_DIRECTORY = ROOT / "sql"


def rows(connection, query):
    return [dict(row) for row in connection.execute(query)]


def load_sql(filename):
    return (SQL_DIRECTORY / filename).read_text(encoding="utf-8").strip()


def main():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    kpis = dict(
        connection.execute(
            """
            SELECT
                COUNT(DISTINCT CUSTOMER_ID) AS customers,
                COUNT(ACTIVATED) AS activations,
                SUM(CASE WHEN ACTIVATED IS NOT NULL AND VERIFIED IS NOT NULL THEN 1 ELSE 0 END) AS completions,
                ROUND(
                    100.0 * SUM(CASE WHEN ACTIVATED IS NOT NULL AND VERIFIED IS NOT NULL THEN 1 ELSE 0 END)
                    / NULLIF(COUNT(ACTIVATED), 0),
                    2
                ) AS conversionRate
            FROM customer_offers
            """
        ).fetchone()
    )
    kpis["redemptionAmount"] = connection.execute(
        """
        SELECT ROUND(SUM(
            COALESCE(redemptions.VERIFIED_REDEMPTION_COUNT, 0)
            * COALESCE(redemptions.OFFER_AMOUNT, 0)
        ), 2)
        FROM customer_offers AS offers
        LEFT JOIN customer_offer_redemptions AS redemptions
            ON redemptions.CUSTOMER_OFFER_ID = offers.ID
        """
    ).fetchone()[0]

    activation_leaders = rows(
        connection,
        """
        SELECT CUSTOMER_ID AS customerId, COUNT(ACTIVATED) AS activations
        FROM customer_offers
        GROUP BY CUSTOMER_ID
        ORDER BY activations DESC, CUSTOMER_ID
        LIMIT 100
        """,
    )

    inactive_customers = rows(
        connection,
        """
        WITH activation_cutoff AS (
            SELECT datetime(MAX(ACTIVATED), '-2 months') AS cutoffDate
            FROM customer_offers
        ),
        customer_latest_activation AS (
            SELECT CUSTOMER_ID AS customerId, MAX(ACTIVATED) AS latestActivation
            FROM customer_offers
            GROUP BY CUSTOMER_ID
        )
        SELECT customerId, latestActivation
        FROM customer_latest_activation
        CROSS JOIN activation_cutoff
        WHERE latestActivation IS NULL OR datetime(latestActivation) < cutoffDate
        ORDER BY customerId
        """,
    )

    conversion_cte = """
        WITH customer_conversion AS (
            SELECT
                CUSTOMER_ID AS customerId,
                COUNT(ACTIVATED) AS activations,
                SUM(CASE WHEN ACTIVATED IS NOT NULL AND VERIFIED IS NOT NULL THEN 1 ELSE 0 END) AS completions,
                ROUND(
                    100.0 * SUM(CASE WHEN ACTIVATED IS NOT NULL AND VERIFIED IS NOT NULL THEN 1 ELSE 0 END)
                    / NULLIF(COUNT(ACTIVATED), 0),
                    2
                ) AS conversionRate
            FROM customer_offers
            GROUP BY CUSTOMER_ID
        )
    """
    conversion_leaders = rows(
        connection,
        conversion_cte
        + """
        SELECT customerId, activations, completions, conversionRate
        FROM customer_conversion
        ORDER BY conversionRate DESC, activations DESC, customerId
        LIMIT 100
        """,
    )
    conversion_distribution = rows(
        connection,
        conversion_cte
        + """
        SELECT
            CASE
                WHEN conversionRate IS NULL THEN 'No activations'
                WHEN conversionRate = 0 THEN '0%'
                WHEN conversionRate <= 5 THEN '>0–5%'
                WHEN conversionRate <= 10 THEN '>5–10%'
                WHEN conversionRate <= 20 THEN '>10–20%'
                WHEN conversionRate <= 50 THEN '>20–50%'
                ELSE '>50%'
            END AS label,
            COUNT(*) AS customers,
            CASE
                WHEN conversionRate IS NULL THEN 1
                WHEN conversionRate = 0 THEN 2
                WHEN conversionRate <= 5 THEN 3
                WHEN conversionRate <= 10 THEN 4
                WHEN conversionRate <= 20 THEN 5
                WHEN conversionRate <= 50 THEN 6
                ELSE 7
            END AS sortOrder
        FROM customer_conversion
        GROUP BY label
        ORDER BY sortOrder
        """,
    )
    for item in conversion_distribution:
        item.pop("sortOrder", None)

    redemption_leaders = rows(
        connection,
        """
        SELECT
            offers.CUSTOMER_ID AS customerId,
            ROUND(SUM(
                COALESCE(redemptions.VERIFIED_REDEMPTION_COUNT, 0)
                * COALESCE(redemptions.OFFER_AMOUNT, 0)
            ), 2) AS redemptionAmount
        FROM customer_offers AS offers
        LEFT JOIN customer_offer_redemptions AS redemptions
            ON redemptions.CUSTOMER_OFFER_ID = offers.ID
        GROUP BY offers.CUSTOMER_ID
        ORDER BY redemptionAmount DESC, offers.CUSTOMER_ID
        LIMIT 100
        """,
    )

    payload = {
        "kpis": kpis,
        "activationLeaders": activation_leaders,
        "inactiveCustomers": inactive_customers,
        "inactiveWithNoActivation": sum(
            item["latestActivation"] is None for item in inactive_customers
        ),
        "conversionLeaders": conversion_leaders,
        "conversionDistribution": conversion_distribution,
        "redemptionLeaders": redemption_leaders,
        "sql": {
            "activations": load_sql("01_offer_activations_by_customer.sql"),
            "inactive": load_sql("02_customers_without_recent_activations.sql"),
            "conversion": load_sql("03_activation_conversion_rate_by_customer.sql"),
            "redemption": load_sql("04_total_redemption_amount_by_customer.sql"),
        },
    }

    OUTPUT.write_text(
        "window.WHOBW_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    connection.close()


if __name__ == "__main__":
    main()
