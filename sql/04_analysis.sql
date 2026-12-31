-- 04 ANALYSIS: the questions a finance or operations lead would ask.

-- Q1. How much should we have collected, and how much is still owed?
SELECT ROUND(SUM(net_sales), 2) AS net_sales, ROUND(SUM(expected_fee), 2) AS expected_fee,
       ROUND(SUM(collected), 2) AS collected,
       ROUND(SUM(CASE WHEN difference > 1  THEN difference  ELSE 0 END), 2) AS still_owed,
       ROUND(SUM(CASE WHEN difference < -1 THEN -difference ELSE 0 END), 2) AS to_refund
FROM v_reconciliation;

-- Q2. What state is each monthly account in?
SELECT recon_status, COUNT(*) AS accounts, ROUND(SUM(difference), 2) AS net_difference
FROM v_reconciliation GROUP BY recon_status ORDER BY accounts DESC;

-- Q3. Which airports owe the most, and what share of the total is that so far?
WITH owed AS (
  SELECT airport_id, SUM(CASE WHEN difference > 1 THEN difference ELSE 0 END) AS still_owed
  FROM v_reconciliation GROUP BY airport_id)
SELECT airport_id, ROUND(still_owed, 2) AS still_owed,
       RANK() OVER (ORDER BY still_owed DESC) AS position,
       ROUND(100.0 * SUM(still_owed) OVER (ORDER BY still_owed DESC)
             / SUM(still_owed) OVER (), 1) AS running_share_pct
FROM owed ORDER BY still_owed DESC;

-- Q4. Is collection getting better or worse each month?
-- Overpayments are capped so they cannot hide another retailer's debt.
SELECT fee_period, ROUND(SUM(expected_fee), 2) AS expected_fee,
       ROUND(100.0 * SUM(MIN(collected, expected_fee)) / SUM(expected_fee), 1) AS collection_rate_pct,
       SUM(paid_late) AS late_accounts
FROM v_reconciliation GROUP BY fee_period ORDER BY fee_period;

-- Q5. Who should the team contact first?
SELECT retailer_id, airport_id, COUNT(*) AS months_owing, ROUND(SUM(difference), 2) AS still_owed,
       SUM(failed_attempts) AS failed_attempts, SUM(reversals) AS reversals
FROM v_reconciliation WHERE difference > 1
GROUP BY retailer_id, airport_id ORDER BY still_owed DESC LIMIT 10;
