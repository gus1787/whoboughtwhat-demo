# WhoBoughtWhat?

A small analytics-engineering project: load four CSV files into SQLite with
Python, answer four customer questions in SQL, and show the results in a static
dashboard.

**All data here is made up.** `scripts/generate_sample_data.py` creates it from
a fixed random seed. The project began as a take-home exercise. The exercise's
own data, starter code and instructions are not included.

## The questions

1. How many offers has each customer activated?
2. Which customers have not activated an offer in the last two months?
3. What share of activated offers does each customer complete?
4. How much has each customer redeemed?

The queries are in `sql/`, and [the notes](sql/SUMMARY.md) explain the assumptions.

## Run it

Needs Python 3 and nothing else.

```bash
python3 scripts/generate_sample_data.py     # write data/*.csv
python3 pipeline/main.py                    # build whoboughtwhat.db
python3 scripts/generate_dashboard_data.py  # refresh docs/dashboard-data.js
python3 -m unittest discover tests          # run the tests
python3 -m http.server 8000 --directory docs
```

Then open `http://localhost:8000`. The import is repeatable: each run replaces
the rows instead of adding duplicates.

## License

MIT. See [LICENSE](LICENSE).
