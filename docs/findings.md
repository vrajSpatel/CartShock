# Findings

Prices run from January 2019 to October 2026, CPI to November 2026.

## Which items rose the most and least?

![Largest and smallest changes](charts/1-movers.png)

Beef is the clearest story. Ground beef more than doubled in Nova Scotia, from $7.94 to $16.42 a kilogram, and four of the ten largest increases are beef cuts. Pork shoulder is at the top, but its price swings a lot: comparing full years it is up 32%, not 111%.

The items that fell are nearly all fresh vegetables, and much of that is the season. Comparing full years, only cabbage and canned tuna are cheaper in Nova Scotia than in 2019, and only by about 1%.

## Is Nova Scotia more expensive than the rest of the country?

![Gap between Nova Scotia and Canada](charts/2-ns-vs-canada.png)

Yes. Over the latest 12 months, 94 of 106 items cost more in Nova Scotia than the national average, and the typical gap is 4.8%. Fruit, mushrooms, broccoli and cooking oil have the widest gaps. Chicken thighs, 2 L milk and pasta sauce are clearly cheaper here.

## Did groceries outpace inflation?

![Groceries and overall CPI](charts/3-groceries-vs-inflation.png)

Yes. Since January 2019, grocery prices are up 37% in Nova Scotia against 31% for prices overall. Groceries have been ahead every month since December 2021, and the gap opened up from the second half of 2022. It peaked at 13 points in January 2026 and has roughly halved since, because other prices caught up.

## Which months saw the sharpest jumps?

![Monthly changes in Nova Scotia](charts/4-monthly-jumps.png)

| Month | Typical change | Biggest movers |
|---|---|---|
| March 2020 | +3.6% | White sugar, beef rib cuts, canned pears |
| May 2019 | +3.4% | Meatless burgers, sweet potatoes, carrots |
| May 2026 | +3.1% | Grapes, broccoli, beef rib cuts |
| May 2021 | +2.9% | Pork shoulder, beef rib cuts, grapes |
| November 2021 | +2.8% | Iceberg lettuce, strawberries, romaine lettuce |

Three of the five were in May. March 2020 was the start of the pandemic, and pantry items like sugar and canned fruit led that month.

## What does a week of staples cost?

![Weekly basket](charts/5-basket.png)

The same 15 items cost $60.75 in Nova Scotia in January 2019 and $80.00 in October 2026, up 32%. Across Canada the basket went from $59.37 to $75.66, up 27%. Half a kilogram of ground beef alone added $4.24.

The basket has dairy, eggs, bread, grains, meat, vegetables and fruit in amounts a small household might use in a week. I picked plain items that are sold everywhere and have a price every month. The list is in [`sql/04_basket.sql`](../sql/04_basket.sql).
