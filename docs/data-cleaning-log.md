# Data cleaning log

The rules live in [`sql/01_prices.sql`](../sql/01_prices.sql) and [`sql/02_cpi.sql`](../sql/02_cpi.sql). Raw files are never edited. Row counts for the current download are in [METRICS.md](../METRICS.md).

| What I found | What I did | Why |
|---|---|---|
| Dates are text like `2019-01` | Turned them into the first day of the month | Needed for sorting and month arithmetic |
| Some product names end with a space | Trimmed them | `"Tofu, 350 grams "` would not match `"Tofu, 350 grams"` |
| Size is part of the name (`Butter, 454 grams`) | Split into item, size and unit, and kept the full name | StatCan treats 1 L, 2 L and 4 L milk as separate products, so the full name is the key |
| `Tea (20 bags)` has no comma | Handled on its own | It is the only name in that format |
| Status `..` means not available | Dropped those rows | There is no price to use. All of them are in the territories |
| Codes `x` (suppressed) and `F` (too unreliable) | Filtered out as well | None are in the current file, but StatCan lists them as possible |
| Whitehorse and Yellowknife start in September 2025 | Left out | There is no 2019 price to compare with |
| Deodorant, toothpaste, shampoo and laundry detergent | Left out | They are in the table but they aren't food |
| Newfoundland and Labrador has no 4 L milk price | Kept the province, but it gets no basket total | A 14-item basket would look cheaper than it is |

No prices were filled in or estimated.

## Breaks to know about

**January 2024.** StatCan added more retailers to the sample and warns about comparing across that month. Typical prices fell about 2.5% in Nova Scotia and 2.3% in Canada that month. I keep the month in the price lines, mark it on the charts, and leave it out of the ranking of sharpest jumps. Every "since 2019" figure crosses this break.

**Season.** The latest price month is October, and January is an expensive month for fresh vegetables. Peppers look 21% cheaper than in January 2019, but comparing full years they are 6% dearer. `item_change` has both versions.

**Average price is not inflation.** These are average prices paid, so they also move when shoppers switch brands. For the inflation question I use the Consumer Price Index instead.

## CPI choices

- Groceries are "Food purchased from stores". The broader "Food" series includes restaurants.
- Both series are rebased so January 2019 equals 100.
- CPI is released earlier than the price table, so it can run one month ahead.
