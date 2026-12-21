"""Write four CSV files of made-up customers and offers.

Every row comes from a seeded random generator. Nothing is sampled, copied or
fitted from real data, and the same seed always gives the same files.
"""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


OUTPUT = Path(__file__).resolve().parent.parent / "data"
SEED = 2025
CUSTOMERS = 5_000
OFFERS = 1_200
START = datetime(2025, 1, 1)
END = datetime(2025, 7, 1)
REWARD_TYPES = ["cash_back", "bonus", "points"]
AMOUNTS = [0.25, 0.5, 0.75, 1, 1.5, 2, 3, 5]


def stamp(moment):
    return moment.strftime("%Y-%m-%d %H:%M:%S") if moment else ""


def between(rng, start, end):
    return start + timedelta(seconds=rng.randint(0, int((end - start).total_seconds()) - 1))


def generate(seed=SEED, customers=CUSTOMERS, offers=OFFERS):
    """Return {table name: (header, rows)} for the four tables."""
    rng = random.Random(seed)

    offer_rewards = []
    amounts = {}
    for offer_id in range(1, offers + 1):
        amounts[offer_id] = rng.choice(AMOUNTS)
        created = stamp(between(rng, START - timedelta(days=30), START))
        offer_rewards.append(
            [offer_id, offer_id, rng.choice(REWARD_TYPES), amounts[offer_id], created, created]
        )

    customer_offers, customer_rewards, redemptions = [], [], []
    for customer_id in range(1, customers + 1):
        # A few customers go quiet early, so "not active lately" has an answer.
        last_day = START + timedelta(days=90) if rng.random() < 0.12 else END
        completion_rate = rng.betavariate(1.5, 6)
        offer_count = min(offers, 1 + int(rng.lognormvariate(2.0, 0.9)))

        for offer_id in rng.sample(range(1, offers + 1), offer_count):
            # Some offers are saved but never activated.
            activated = None if rng.random() < 0.04 else between(rng, START, last_day)
            verified = None
            if activated and rng.random() < completion_rate:
                verified = min(activated + timedelta(hours=rng.uniform(1, 240)), END)
            row_id = len(customer_offers) + 1
            customer_offers.append(
                [row_id, customer_id, offer_id, stamp(activated), stamp(verified)]
            )
            if verified:
                count = rng.choices([1, 2, 3], [85, 12, 3])[0]
                customer_rewards.append(
                    [len(customer_rewards) + 1, customer_id, offer_id, stamp(verified), stamp(activated)]
                )
                redemptions.append(
                    [len(redemptions) + 1, row_id, count, count, amounts[offer_id], stamp(verified)]
                )

    return {
        "offer_rewards": (
            ["ID", "OFFER_ID", "TYPE", "AMOUNT", "CREATED_AT", "UPDATED_AT"], offer_rewards),
        "customer_offers": (
            ["ID", "CUSTOMER_ID", "OFFER_ID", "ACTIVATED", "VERIFIED"], customer_offers),
        "customer_offer_rewards": (
            ["ID", "CUSTOMER_ID", "OFFER_REWARD_ID", "FINISHED", "CREATED_AT"], customer_rewards),
        "customer_offer_redemptions": (
            ["ID", "CUSTOMER_OFFER_ID", "VERIFIED_REDEMPTION_COUNT",
             "SUBMITTED_REDEMPTION_COUNT", "OFFER_AMOUNT", "CREATED_AT"], redemptions),
    }


def main():
    OUTPUT.mkdir(exist_ok=True)
    for table, (header, rows) in generate().items():
        path = OUTPUT / f"{table}.csv"
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
        print(f"{path.name}: {len(rows):,} rows")


if __name__ == "__main__":
    main()
