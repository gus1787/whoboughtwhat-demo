-- Question 1: What is the total count of offer activations for each customer?
-- COUNT(ACTIVATED) counts only rows with an activation timestamp. 
-- No offers activated are still kept in the dataset with a count of 0. 
-- Doesn't take into account issues with data validation in the activated column, or missing customer ID's. You'd want to validate the data before running this query.

SELECT
    CUSTOMER_ID,
    COUNT(ACTIVATED) AS OFFER_ACTIVATION_COUNT
FROM customer_offers
GROUP BY CUSTOMER_ID
ORDER BY OFFER_ACTIVATION_COUNT DESC, CUSTOMER_ID;
