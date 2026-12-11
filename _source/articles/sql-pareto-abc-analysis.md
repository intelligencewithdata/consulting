---
slug: insights-sql-pareto-abc-analysis
title: Which customers drive your revenue? ABC analysis in SQL
dek: Use one SQL query with a running total to rank customers by revenue and sort them into A, B and C groups, so you know where to focus your time.
category: SQL
author: efua-angela
audience: consulting
date: 2026-12-11
---

Most businesses know their total revenue. Fewer know **how concentrated it is**: spread evenly across many customers, or coming mostly from a handful of accounts? The answer changes how you plan account management and sales effort.

The classic way to answer it is an **ABC analysis**, sometimes called a Pareto analysis after the "80/20 rule". You rank customers from biggest to smallest, add up their revenue as you go, and split them into three groups. If your sales data sits in a database, one SQL query does the whole job.

This article builds that query step by step, including the two details that quietly put customers in the wrong group.

## In short

- Total each customer's revenue for a **fixed period**, then rank customers from **highest to lowest**.
- Use `SUM(...) OVER (ORDER BY ...)` to build a **running total**, and `SUM(...) OVER ()` for the **grand total**.
- Add a **tie-breaker and a `ROWS` frame**, or customers with equal revenue get the same running total and can land in the wrong group.
- Multiply by **`100.0`** before dividing, so integer division doesn't turn every percentage into zero.

## What ABC analysis tells you

The idea is simple. Sort customers by revenue, then group them by how much of the total they account for:

- **A customers** bring in the first 80% of revenue. These are the accounts you can't afford to lose.
- **B customers** bring in the next 15%, taking you to 95%. Steady, and often the best source of growth.
- **C customers** make up the last 5%. Many accounts, little revenue each.

The 80% and 95% cut-offs are a common convention, not a law. **Agree them with whoever will act on the list**, and keep them the same between runs.

The query follows five steps:

[[fig:sql-abc-steps]]

## The sample data

The examples use one table of orders:

```sql
orders (order_id, customer_id, order_date, amount)
```

We'll analyse the twelve months from 1 December 2025 to 30 November 2026. Ten customers ordered in that period, with combined revenue of exactly 10,000, to keep the percentages easy to follow.

## Step 1: total revenue per customer

First, turn many order rows into **one row per customer**. Filter to the period you care about, then group:

```sql
SELECT customer_id,
       SUM(amount) AS revenue
FROM orders
WHERE order_date >= '2025-12-01'
  AND order_date <  '2026-12-01'
GROUP BY customer_id
ORDER BY revenue DESC;
```

Using `>=` for the start date and `<` for the day after the end date includes the whole of the last day, even if your dates also hold a time.

**Always fix the period.** An ABC analysis over "all time" rewards customers who were large years ago and have since stopped buying. Twelve months is a sensible default.

If your revenue comes from joining several tables, check the totals first. A join that duplicates rows inflates some customers; see our article on the [join fan-out problem](insights-sql-join-fan-out.html).

## Step 2: build a running total

A running total adds each customer's revenue to everyone ranked above them. In SQL that's `SUM` used as a **window function**, with an `ORDER BY` inside `OVER`. Here is the version most people write first:

```sql
WITH customer_sales AS (
    SELECT customer_id,
           SUM(amount) AS revenue
    FROM orders
    WHERE order_date >= '2025-12-01'
      AND order_date <  '2026-12-01'
    GROUP BY customer_id
)
SELECT customer_id,
       revenue,
       SUM(revenue) OVER (ORDER BY revenue DESC) AS running_revenue
FROM customer_sales;
```

It runs without error and looks right, until two customers have the same revenue.

## The tie trap: RANGE versus ROWS

In our sample, customers C04 and C05 both spent 800. The query above gives them **both** a running total of 8,800. Neither customer ever shows the 8,000 you'd expect after C04.

This isn't a bug in the database. Microsoft's documentation for the [OVER clause](https://learn.microsoft.com/en-us/sql/t-sql/queries/select-over-clause-transact-sql) explains that when you give an `ORDER BY` but no `ROWS` or `RANGE`, the default frame is **`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`**. A `RANGE` frame includes **every row with the same `ORDER BY` value** as the current row, so tied customers are added together. SQLite and other databases that follow the SQL standard behave the same way.

The fix has two parts:

1. **Add a tie-breaker** to the `ORDER BY`, such as `customer_id`, so every customer has a fixed position.
2. **Ask for a `ROWS` frame**, which counts physical rows one at a time instead of grouping equal values.

[[fig:sql-abc-ties]]

It changes the result. With the default frame, C04 appears to reach 88% and drops into group B. With the fix, C04 takes you to exactly 80% and stays in group A.

## Step 3: percentages and groups

Now add the grand total and work out each customer's group. `SUM(revenue) OVER ()`, with empty brackets, treats the whole result as one window, so every row gets the same grand total.

```sql
WITH customer_sales AS (
    SELECT customer_id,
           SUM(amount) AS revenue
    FROM orders
    WHERE order_date >= '2025-12-01'
      AND order_date <  '2026-12-01'
    GROUP BY customer_id
),
running AS (
    SELECT customer_id,
           revenue,
           SUM(revenue) OVER (
               ORDER BY revenue DESC, customer_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS running_revenue,
           SUM(revenue) OVER () AS total_revenue
    FROM customer_sales
),
banded AS (
    SELECT customer_id,
           revenue,
           ROUND(100.0 * running_revenue / total_revenue, 1)
               AS cumulative_pct,
           CASE
               WHEN running_revenue - revenue < 0.80 * total_revenue
                   THEN 'A'
               WHEN running_revenue - revenue < 0.95 * total_revenue
                   THEN 'B'
               ELSE 'C'
           END AS abc_band
    FROM running
)
SELECT customer_id, revenue, cumulative_pct, abc_band
FROM banded
ORDER BY revenue DESC, customer_id;
```

Two details are worth understanding:

1. **`100.0 *` comes first.** If `revenue` is stored as a whole number, `running_revenue / total_revenue` is integer division. Microsoft's documentation for the [division operator](https://learn.microsoft.com/en-us/sql/t-sql/language-elements/divide-transact-sql) confirms that an integer divided by an integer returns an integer with the fractional part **truncated**, so 8,000 / 10,000 returns 0. Multiplying by `100.0` first makes the calculation decimal. SQLite behaves the same way.
2. **The `CASE` looks at revenue before this customer.** `running_revenue - revenue` is the share already covered by bigger customers. Testing that, rather than the running total itself, puts the customer who **crosses** the 80% line into group A. Without it, a very large customer who takes you from 30% to 85% would be labelled B.

[[fig:sql-abc-result]]

## Step 4: a one-line summary

For a management meeting, the detail matters less than the shape. Replace the final `SELECT` with a summary by group:

```sql
SELECT abc_band,
       COUNT(*)     AS customers,
       SUM(revenue) AS revenue,
       ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 1)
           AS revenue_pct
FROM banded
GROUP BY abc_band
ORDER BY abc_band;
```

`SUM(SUM(revenue)) OVER ()` looks odd, but it reads naturally from the inside out: total each group, then add those group totals together for the grand total. In the sample, **4 of 10 customers bring in 80% of revenue**, 3 bring in 16% and the last 3 bring in 4%.

## Putting the groups to work

An ABC list is only useful if it changes what people do:

1. **Protect group A.** Give each A customer a named contact and watch their ordering closely.
2. **Grow group B.** These customers already buy from you and often have room to buy more.
3. **Simplify group C.** Consider lower-touch service, such as online ordering, rather than dropping them.
4. **Watch the concentration.** If group A shrinks to two or three customers, your revenue depends on very few relationships.
5. **Re-run it regularly.** Use the same cut-offs each quarter and track who moves between groups.

The same approach works for **products** as well as customers: swap `customer_id` for a product code and you have the stock-focused version of ABC analysis.

## The bottom line

ABC analysis turns a single revenue figure into a clear picture of **where your money actually comes from**. In SQL it takes one query: total each customer over a fixed period, build a running total with `SUM(...) OVER`, divide by the grand total and band the results with `CASE`.

Watch the two traps that misplace customers silently: add a **tie-breaker with a `ROWS` frame**, and multiply by **`100.0`** before you divide. Get those right and you'll have a dependable, repeatable list of the customers who matter most.
