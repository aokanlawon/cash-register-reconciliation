-- 01 SCHEMA (SQLite). All data in this project is synthetic.
DROP TABLE IF EXISTS airports; DROP TABLE IF EXISTS retailers;
DROP TABLE IF EXISTS z_reports; DROP TABLE IF EXISTS collections;

CREATE TABLE airports  (airport_id TEXT PRIMARY KEY, airport_name TEXT, size_band TEXT);
CREATE TABLE retailers (retailer_id TEXT PRIMARY KEY, retailer_name TEXT,
                        airport_id TEXT REFERENCES airports(airport_id), category TEXT);
-- One end-of-day till report per retailer per day.
-- No primary key on purpose: the raw feed can contain duplicates, and we want to find them.
CREATE TABLE z_reports (z_report_no TEXT, retailer_id TEXT, sale_date TEXT, net_sales REAL);
-- Every direct debit attempt, including the ones that failed or were reversed.
CREATE TABLE collections (collection_id TEXT PRIMARY KEY, retailer_id TEXT, fee_period TEXT,
                          attempt_no INTEGER, amount REAL, collection_date TEXT, status TEXT);
