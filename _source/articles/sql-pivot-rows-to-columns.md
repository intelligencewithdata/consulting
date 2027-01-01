---
slug: insights-sql-pivot-rows-to-columns
title: Turn rows into columns in SQL with conditional aggregation
dek: Learn how SUM and COUNT with CASE turn a long list of rows into a clear summary table, with one column per month or status, in any SQL database.
category: SQL
author: elijah-parker
audience: training
date: 2027-01-01
---

Most data arrives **long**: one row per order, per month or per status. That shape is ideal for storing and filtering, but it's hard to read. A manager asking "how did each region do in October, November and December?" wants one row per region and **one column per month**.

Turning rows into columns is called **pivoting**. Excel and Power BI do it with a click, but it is worth knowing how to do it in SQL too. You can hand over a finished summary, feed it into another query, or check a report's figures at the source. This article shows the technique that works in every major SQL database, **conditional aggregation**, and the two mistakes that catch beginners most often.

## In short

- **Conditional aggregation** means putting a `CASE` expression inside `SUM` or `COUNT`, so each column only adds up the rows that match it.
- Add `ELSE 0` inside `SUM` if you want **0 rather than NULL** when a group has no matching rows.
- For counts, use `COUNT(CASE WHEN ... THEN 1 END)` with **no `ELSE`**, or switch to `SUM(... ELSE 0)`. `COUNT` with `ELSE 0` counts every row.
- SQL Server and Microsoft Fabric also have a `PIVOT` operator, but you still have to **list every column by name**.

## The sample data

The examples use one small table of orders. Each order has a region, a month, a status and an amount.

```sql
CREATE TABLE orders (
    order_id    INTEGER,
    region      VARCHAR(20),
    order_month VARCHAR(7),
    status      VARCHAR(20),
    amount      DECIMAL(10,2)
);

INSERT INTO orders VALUES
(1, 'North', '2026-10', 'Completed', 120.00),
(2, 'North', '2026-10', 'Refunded',   30.00),
(3, 'North', '2026-11', 'Completed', 200.00),
(4, 'North', '2026-12', 'Completed', 150.00),
(5, 'South', '2026-10', 'Completed',  80.00),
(6, 'South', '2026-11', 'Completed', 110.00),
(7, 'South', '2026-11', 'Refunded',   40.00),
(8, 'South', '2026-12', 'Completed',  90.00),
(9, 'West',  '2026-10', 'Completed',  60.00),
(10,'West',  '2026-12', 'Completed', 140.00);
```

Notice that **West has no orders in November**. That gap matters later.

## Step 1: the long summary

The first query most people write groups by both region and month:

```sql
SELECT region, order_month, SUM(amount) AS order_value
FROM orders
GROUP BY region, order_month
ORDER BY region, order_month;
```

The numbers are right, but the result has eight rows. To compare one region across the three months, your eyes have to jump up and down the list. West simply has no November row, which is easy to miss.

## Step 2: one column per month

To pivot, group by **region only**, and build each month column with a `CASE` expression inside `SUM`:

```sql
SELECT region,
       SUM(CASE WHEN order_month = '2026-10' THEN amount ELSE 0 END) AS oct_2026,
       SUM(CASE WHEN order_month = '2026-11' THEN amount ELSE 0 END) AS nov_2026,
       SUM(CASE WHEN order_month = '2026-12' THEN amount ELSE 0 END) AS dec_2026,
       SUM(amount) AS total
FROM orders
GROUP BY region
ORDER BY region;
```

Now there are three rows, one per region, and each month sits side by side with a total at the end.

[[fig:sql-pivot-shapes]]

## How it works, row by row

It helps to picture what happens before the grouping. For every order, each `CASE` expression asks one question: **"is this order in my month?"** If yes, it returns the amount. If not, it returns 0.

So each order's amount lands in exactly one month column, with zeros in the others. `GROUP BY region` then adds each column up separately. The result is one total per month for each region.

[[fig:sql-pivot-case-rows]]

This is why the technique is called **conditional aggregation**: the aggregation (`SUM`) only counts values that meet a condition (`CASE WHEN`). Because it uses nothing more than `CASE`, `SUM` and `GROUP BY`, the same query runs in SQL Server, PostgreSQL, MySQL, SQLite and the SQL endpoints in Microsoft Fabric.

## Mistake 1: forgetting ELSE 0 and getting NULL

What happens if you leave out `ELSE 0`?

```sql
SELECT region,
       SUM(CASE WHEN order_month = '2026-11' THEN amount END) AS nov_2026
FROM orders
GROUP BY region
ORDER BY region;
```

A `CASE` with no `ELSE` returns **NULL** when nothing matches. `SUM` ignores NULLs, so North and South are unaffected. But West has no November orders at all, so every value it sees is NULL, and the result for West is **NULL rather than 0**.

That blank can cause trouble later. Adding `nov_2026` to another column gives NULL, and some tools show it as an empty cell that looks like missing data. Use `ELSE 0` when a missing month really means "no sales", or wrap the sum in `COALESCE(..., 0)`.

## Mistake 2: COUNT with ELSE 0 counts everything

Pivoting also works for counts. Suppose you want the number of refunded orders per region. This looks sensible, but it is wrong:

```sql
SELECT region,
       COUNT(CASE WHEN status = 'Refunded' THEN 1 ELSE 0 END) AS refunds
FROM orders
GROUP BY region
ORDER BY region;
```

It returns 4 refunds for North, 4 for South and 2 for West, which is **every order**. The reason is that `COUNT(expression)` counts every value that isn't NULL, and **0 is not NULL**. The `CASE` never returns NULL, so every row is counted.

There are two correct versions. Either drop the `ELSE`, so non-matching rows become NULL and `COUNT` skips them, or use `SUM` with `ELSE 0`:

```sql
SELECT region,
       COUNT(*) AS orders,
       COUNT(CASE WHEN status = 'Refunded' THEN 1 END) AS refunds,
       SUM(CASE WHEN status = 'Refunded' THEN 1 ELSE 0 END) AS refunds_check
FROM orders
GROUP BY region
ORDER BY region;
```

Both columns now give 1 refund for North, 1 for South and 0 for West. Pick one style and use it consistently across your queries.

## Going further: percentages in the same query

Because each conditional column is just a number, you can do arithmetic with it. This query shows what share of each region's order value was refunded:

```sql
SELECT region,
       SUM(amount) AS total,
       ROUND(100.0 * SUM(CASE WHEN status = 'Refunded' THEN amount ELSE 0 END)
             / SUM(amount), 1) AS refunded_pct
FROM orders
GROUP BY region
ORDER BY region;
```

North refunded 6.0% of its order value, South 12.5% and West 0%. Multiplying by `100.0` rather than `100` matters in databases such as SQL Server and SQLite, where dividing one whole number by another throws away the decimal part.

## What about the PIVOT operator?

SQL Server has a dedicated `PIVOT` operator. Microsoft's documentation describes it as turning "the unique values from one column in the expression into multiple columns in the output". It also applies to Azure SQL and to the SQL analytics endpoint, Warehouse and SQL database in Microsoft Fabric. [Microsoft's guide to PIVOT and UNPIVOT](https://learn.microsoft.com/en-us/sql/t-sql/queries/from-using-pivot-and-unpivot) shows the syntax with worked examples.

Two points are worth knowing before you choose it:

1. **You still list every output column by name.** The syntax expects each pivoted value in an `IN (...)` list, just as conditional aggregation needs one `CASE` per column. Neither approach adds new months on its own.
2. **Empty cells come back as NULL.** In Microsoft's own example, a column with no matching data shows NULL, so you may still need `COALESCE`.

`PIVOT` is not part of every database, so conditional aggregation is the more portable skill. It is also easier to extend: you can mix sums, counts and percentages in one query, as above.

If the list of columns changes every month, consider leaving the data long in SQL and pivoting in the reporting tool instead. A Power BI matrix or an Excel PivotTable adds new columns automatically.

## The bottom line

Pivoting turns a long list into a summary people can read across. In SQL, the reliable way to do it is **conditional aggregation**: group by the rows you want, and build each column with `SUM(CASE WHEN ... THEN amount ELSE 0 END)`.

Remember the two traps. Without `ELSE 0`, empty groups come back as **NULL**. With `COUNT`, adding `ELSE 0` makes it **count every row**. Get those right and the same pattern handles monthly totals, status counts and percentages in a single query.
