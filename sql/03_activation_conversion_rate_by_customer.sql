-- Question 3: What is the activated-to-complete conversion rate for each customer?
-- An activated offer has an ACTIVATED timestamp. A completed activated offer
-- has both ACTIVATED and VERIFIED timestamps. If they don't have either then it shows as null. 


SELECT
    CUSTOMER_ID,
    COUNT(ACTIVATED) AS ACTIVATED_OFFER_COUNT,
    SUM(
        CASE
            WHEN ACTIVATED IS NOT NULL AND VERIFIED IS NOT NULL THEN 1
            ELSE 0
        END
    ) AS COMPLETED_OFFER_COUNT,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN ACTIVATED IS NOT NULL AND VERIFIED IS NOT NULL THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(ACTIVATED), 0),
        2
    ) AS CONVERSION_RATE_PERCENT
FROM customer_offers
GROUP BY CUSTOMER_ID
ORDER BY CONVERSION_RATE_PERCENT DESC, CUSTOMER_ID;
