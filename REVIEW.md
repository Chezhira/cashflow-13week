# Weekly reconciliation prototype

Supply weekly.csv with exactly 13 consecutive weeks. The columns are week_start, entity, currency, opening, receipts, payments and closing. Use ISO dates, one currency, one entity and nonnegative receipts and payments with up to two decimals. The first date must equal --week-start. The tool validates supplied balances and writes forecast.csv on success. It does not predict future cash flows. Use a separate output folder per run.
