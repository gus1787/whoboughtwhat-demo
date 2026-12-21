-- Question 2: Which customers have not activated an offer in the last two months?
-- We separate out what orders were activated in the last two months. 
-- We then find the latest activation for each customer and compare it to the cutoff date.
-- This first method just ensures we're being descriptive with the CTE's. 
-- Honestly depending on how you want to setup the date range, you'd probably adjust it to be for the 
-- beginning of your current month, and then look back two months from there. 


WITH activation_cutoff AS (
    SELECT datetime(MAX(ACTIVATED), '-2 months') AS CUTOFF_DATE
    FROM customer_offers
),
customer_latest_activation AS (
    SELECT
        CUSTOMER_ID,
        MAX(ACTIVATED) AS LATEST_ACTIVATION
    FROM customer_offers
    GROUP BY CUSTOMER_ID
)
SELECT
    customer_latest_activation.CUSTOMER_ID,
    customer_latest_activation.LATEST_ACTIVATION
FROM customer_latest_activation
CROSS JOIN activation_cutoff
WHERE customer_latest_activation.LATEST_ACTIVATION IS NULL
   OR datetime(customer_latest_activation.LATEST_ACTIVATION) < activation_cutoff.CUTOFF_DATE
ORDER BY customer_latest_activation.CUSTOMER_ID;

--You could also do this in a single query without the CTE's, but I think it is more readable with them.

-- SELECT
--     CUSTOMER_ID,
--     MAX(ACTIVATED) AS LATEST_ACTIVATION
-- FROM customer_offers
-- GROUP BY CUSTOMER_ID
-- HAVING MAX(ACTIVATED) IS NULL
--     OR datetime(MAX(ACTIVATED)) < (
--         SELECT datetime(MAX(ACTIVATED), '-2 months')
--         FROM customer_offers
--     )
-- ORDER BY CUSTOMER_ID;