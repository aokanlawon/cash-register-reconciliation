# Build the Power BI report

The report file (.pbix) is not included. Build it from these steps in Power BI Desktop.

1. **Load the data.** Get data > Text/CSV. Load the three files in `powerbi/data`. In Power Query, set `fee_period` to Text and the money columns to Decimal number.
2. **Create the model.** In Model view, make two relationships:
   - `dim_retailer[retailer_id]` 1 to many `fact_reconciliation[retailer_id]`
   - `dim_airport[airport_id]` 1 to many `fact_reconciliation[airport_id]`

   Delete any link Power BI adds between `dim_airport` and `dim_retailer`, so there is only one path to the fact table.
3. **Add the measures** from `measures.dax`. Format Collection rate as a percentage.
4. **Page 1, Overview.** Cards: Expected fee, Collected, Still owed, Collection rate. Column chart: Collection rate by `fee_period`. Bar chart: Still owed by `airport_name`, largest first.
5. **Page 2, Who to chase.** Table: `retailer_id`, `airport_name`, `recon_status`, Still owed, `failed_attempts`, `reversals`. Filter to difference greater than 1. Slicers: airport, month, status.
6. **Label it.** Add this text to both pages: "Made-up data. Portfolio project."

## Check your report

With no filters, the cards should show:

| Measure | Value |
|---|---|
| Expected fee | $816,067.23 |
| Collected | $766,368.22 |
| Still owed | $55,574.81 |
| Collection rate | 93.2% |
| Accounts to chase | 65 |
| Late accounts | 33 |
