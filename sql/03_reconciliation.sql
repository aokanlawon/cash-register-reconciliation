-- 03 RECONCILIATION: expected fee compared with money actually collected.
DROP VIEW IF EXISTS v_reconciliation; DROP VIEW IF EXISTS v_collected;
DROP VIEW IF EXISTS v_expected;       DROP VIEW IF EXISTS v_clean_sales;

-- Rule 2: count each till report once.
CREATE VIEW v_clean_sales AS
SELECT DISTINCT z_report_no, retailer_id, sale_date, net_sales FROM z_reports;

-- Rule 1: the fee is 5% of net sales for the month.
-- The tiny amount added makes exact half cents round up, so SQL agrees with Excel to the cent.
CREATE VIEW v_expected AS
SELECT retailer_id, substr(sale_date, 1, 7) AS fee_period,
       ROUND(SUM(net_sales), 2)        AS net_sales,
       ROUND(SUM(net_sales) * 0.05 + 0.000001, 2) AS expected_fee,
       COUNT(*)                        AS days_reported
FROM v_clean_sales
GROUP BY retailer_id, substr(sale_date, 1, 7);

-- Rule 3: only settled money counts. Failed and reversed debits do not.
CREATE VIEW v_collected AS
SELECT retailer_id, fee_period,
       ROUND(SUM(CASE WHEN status = 'SETTLED' THEN amount ELSE 0 END), 2) AS collected,
       SUM(CASE WHEN status = 'FAILED'   THEN 1 ELSE 0 END) AS failed_attempts,
       SUM(CASE WHEN status = 'REVERSED' THEN 1 ELSE 0 END) AS reversals,
       MAX(CASE WHEN status = 'SETTLED' THEN collection_date END) AS last_settled
FROM collections
GROUP BY retailer_id, fee_period;

-- Rule 4: a difference of up to $1 is treated as rounding.
-- Rule 5: money settled after the 15th of the next month is late.
CREATE VIEW v_reconciliation AS
SELECT e.retailer_id, r.airport_id, r.category, e.fee_period, e.net_sales, e.expected_fee,
       COALESCE(c.collected, 0)                            AS collected,
       ROUND(e.expected_fee - COALESCE(c.collected, 0), 2) AS difference,
       COALESCE(c.failed_attempts, 0)                      AS failed_attempts,
       COALESCE(c.reversals, 0)                            AS reversals,
       CASE WHEN CAST(substr(c.last_settled, 9, 2) AS INTEGER) > 15 THEN 1 ELSE 0 END AS paid_late,
       CASE WHEN COALESCE(c.collected, 0) = 0                     THEN 'Unpaid'
            WHEN ABS(e.expected_fee - c.collected) <= 1           THEN 'Reconciled'
            WHEN c.collected < e.expected_fee                     THEN 'Part paid'
            ELSE 'Overpaid' END                            AS recon_status
FROM v_expected e
JOIN retailers r        ON r.retailer_id = e.retailer_id
LEFT JOIN v_collected c ON c.retailer_id = e.retailer_id AND c.fee_period = e.fee_period;
