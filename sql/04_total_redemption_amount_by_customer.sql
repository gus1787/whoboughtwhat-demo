-- Question 4: What is the total redemption amount for each customer?
-- We just multiply the redemption count by the offer amount and sum it up for each customer.
-- If they don't have any redemptions, we just return 0 for that customer by performing the left join. 

SELECT
    customer_offers.CUSTOMER_ID,
    ROUND(
        SUM(
            COALESCE(customer_offer_redemptions.VERIFIED_REDEMPTION_COUNT, 0)
            * COALESCE(customer_offer_redemptions.OFFER_AMOUNT, 0)
        ),
        2
    ) AS TOTAL_REDEMPTION_AMOUNT
FROM customer_offers
LEFT JOIN customer_offer_redemptions
    ON customer_offer_redemptions.CUSTOMER_OFFER_ID = customer_offers.ID
GROUP BY customer_offers.CUSTOMER_ID
ORDER BY TOTAL_REDEMPTION_AMOUNT DESC, customer_offers.CUSTOMER_ID;
