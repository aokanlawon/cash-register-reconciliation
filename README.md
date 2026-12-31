# Cash register reconciliation

**Did each airport retailer pay the right 5% fee on its sales, and if not, who should we chase first?**

Portfolio project by Ayomide Okanlawon, built with AI assistance. **All data is made up.** It contains no information from any employer, airport or retailer.

## The answer

In the made-up quarter, 93.2% of the $816,067 in fees was collected. $55,575 was still owed, and 10 of 260 retailers owed half of it.

## What I would do first

1. **30 accounts failed two direct debits.** $28,207. That is 51% of all money owed. Call these retailers this week. Check their bank details before trying a third time.
2. **20 accounts had a payment reversed.** $18,639, or 34% of money owed. It looked paid until the bank took it back. Ask the bank for each reason, then collect again.
3. **15 accounts paid only part of the fee.** $8,728, or 16% of money owed. Compare the retailer's sales figure with the till reports, and agree the gap.
4. **12 accounts were charged twice.** $5,876 to give back. Leaving it risks complaints. Refund it, or take it off the next bill.
5. **6 payments matched no retailer.** $3,772 received that cannot be credited to anyone. Hold the money and ask the bank who paid.
6. **105 till reports arrived twice.** Would have overcharged retailers by $3,775. Reject any report number already received.

## What is here

| Folder | Contents |
|---|---|
| `sql` | Table design, data checks, reconciliation and analysis (SQLite) |
| `excel` | Workbook with live formulas that agrees with the SQL to the cent |
| `powerbi` | Clean data, DAX measures and a guide to build the report |
| `data` | The made-up source files, and the list of planted errors |

## Run it

You need Python 3. Nothing else to install.

```
python generate_data.py
python run_project.py
python run_tests.py
```

`generate_data.py` plants errors on purpose, such as duplicate till reports and failed direct debits. `run_tests.py` proves the SQL finds every one.

You can also open `data/ecr.db` in DB Browser for SQLite and run the files in `sql` yourself.

## Business rules

1. The fee is 5% of net sales for the month.
2. Each till report counts once, even if it is received twice.
3. Only settled payments count. Failed and reversed debits stay owed.
4. A difference of up to $1 is treated as rounding.
5. Money settled after the 15th of the next month is late.
6. A payment with no matching retailer is held for investigation.

The $1 and 15th-of-the-month rules are assumptions. In a real project, finance would agree them.

## Limits

- Missing till reports are flagged, not estimated, so the true fee could be higher.
- The data covers one quarter, so it cannot show seasonal patterns.
- Refunds are assumed to be taken off before net sales is reported.
