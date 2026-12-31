-- 02 DATA QUALITY: check the data before trusting any total.

-- Q1. Which till reports were sent more than once?
SELECT z_report_no, retailer_id, sale_date, COUNT(*) AS times_received
FROM z_reports
GROUP BY z_report_no, retailer_id, sale_date
HAVING COUNT(*) > 1
ORDER BY retailer_id, sale_date;

-- Q2. Which retailers have days with no till report? (92 trading days in the quarter)
SELECT r.retailer_id, r.airport_id, 92 - COUNT(DISTINCT z.sale_date) AS missing_days
FROM retailers r
LEFT JOIN z_reports z ON z.retailer_id = r.retailer_id
GROUP BY r.retailer_id, r.airport_id
HAVING COUNT(DISTINCT z.sale_date) < 92
ORDER BY missing_days DESC, r.retailer_id;

-- Q3. Which payments do not belong to any known retailer?
SELECT c.collection_id, c.retailer_id, c.fee_period, c.amount
FROM collections c
LEFT JOIN retailers r ON r.retailer_id = c.retailer_id
WHERE r.retailer_id IS NULL;
