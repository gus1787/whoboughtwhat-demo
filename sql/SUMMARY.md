# SQL notes

Each question has its own SQL file and can be run independently against
`whoboughtwhat.db`. The notes below explain the assumptions behind
the queries.

## 1. Offer activations by customer

An offer counts as activated when `ACTIVATED` contains a timestamp. The query
groups the offers by customer and uses `COUNT(ACTIVATED)`, which ignores `NULL`
values. This keeps customers with no activations in the results with a count of
zero.

## 2. Customers without a recent activation

The made-up records cover January through June 2025. Comparing those dates with
today would label every customer as inactive, so the query uses the latest activation in the dataset as its reference date and looks back two
months. It also returns customers whose activation timestamp is missing.

## 3. Activation-to-completion conversion rate

The conversion rate is completed activated offers divided by activated offers.
An activation requires an `ACTIVATED` timestamp. A completion requires both an
`ACTIVATED` timestamp and a `VERIFIED` timestamp.

The query reports the result as a percentage rounded to two decimal places. A
customer with activated offers but no verified offers receives a rate of 0%.
When a customer has no activated offers, the rate is `NULL` because the
denominator is zero.

## 4. Total redemption amount

`CUSTOMER_OFFER_ID` connects each redemption to the customer who selected the
offer. The total dollar amount is calculated as
`VERIFIED_REDEMPTION_COUNT * OFFER_AMOUNT`.

The query uses a left join to keep customers who have no redemptions. Their
total is reported as zero.

These queries read directly from the four source tables. They do not create or
modify permanent fact tables.
