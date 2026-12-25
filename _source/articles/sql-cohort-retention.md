---
slug: insights-sql-cohort-retention
title: Are new customers coming back? Cohort retention in SQL
dek: Group customers by the month they first bought, then track how many return in each later month. One SQL query gives you a retention table you can act on.
category: SQL
author: thomas-forrester
audience: consulting
date: 2026-12-25
---

Most sales reports tell you how many customers bought this month. They don't tell you whether the customers you won in January are **still buying in April**. A busy month can hide the fact that last quarter's new customers never came back.

**Cohort retention** answers that question. You group customers by the month of their first purchase (their cohort), then count how many of each group buy again one, two and three months later. The result is a small table that shows whether your marketing is bringing in customers who stay, or customers who buy once and disappear.

If your orders are stored in a database, you can build that table with one query. This article walks through it step by step and covers the three mistakes that make the numbers look wrong.

## In short

- A **cohort** is every customer whose first completed order fell in the same month.
- The **month number** is how many calendar months after that first order each later order happened. Month 0 is the first month.
- Count **distinct customers**, not orders, and divide using a **decimal**, or the percentages will be wrong.
- A blank cell can mean **"not enough time has passed yet"**. Don't read it as zero without checking.

## The sample data

The examples use one table of orders, with a status of `Complete` or `Cancelled`:

```sql
CREATE TABLE orders (
    order_id    INTEGER,
    customer_id TEXT,
    order_date  DATE,
    status      TEXT
);
```

The sample holds 21 orders from ten customers, placed between January and the end of April 2026. Customer B ordered twice in January, and customer H's only repeat order was cancelled. Both details matter later.

The queries use SQL Server's `YEAR()`, `MONTH()` and `DATEFROMPARTS()` functions, which [Microsoft documents](https://learn.microsoft.com/en-us/sql/t-sql/functions/datefromparts-transact-sql) for SQL Server, Azure SQL and the Fabric Warehouse and SQL analytics endpoint. In PostgreSQL you would use `EXTRACT(YEAR FROM order_date)` and `DATE_TRUNC('month', order_date)`. The logic is the same everywhere.

The query has four steps:

[[fig:sql-cohort-steps]]

## Step 1: find each customer's first order

Each customer's cohort comes from their **earliest completed order**. `MIN` on a date column returns the earliest date, and `GROUP BY` gives one row per customer:

```sql
SELECT customer_id,
       MIN(order_date) AS first_order_date
FROM orders
WHERE status = 'Complete'
GROUP BY customer_id;
```

Customers A to D first bought in January, E to H in February, and I and J in March.

## Step 2: give every order a month number

Next, join each order back to that customer's first order date. Two new columns describe each order:

1. **`cohort_month`** is the first day of the month the customer first bought. `DATEFROMPARTS` builds a date from a year, month and day.
2. **`month_number`** is the number of calendar months between the first order and this order.

```sql
WITH first_orders AS (
    SELECT customer_id,
           MIN(order_date) AS first_order_date
    FROM orders
    WHERE status = 'Complete'
    GROUP BY customer_id
)
SELECT o.customer_id,
       DATEFROMPARTS(YEAR(f.first_order_date), MONTH(f.first_order_date), 1) AS cohort_month,
       (YEAR(o.order_date) - YEAR(f.first_order_date)) * 12
         + (MONTH(o.order_date) - MONTH(f.first_order_date)) AS month_number
FROM orders AS o
JOIN first_orders AS f
  ON f.customer_id = o.customer_id
WHERE o.status = 'Complete';
```

The month number formula turns each date into a count of months and subtracts one from the other. An order in March 2026 from a customer who started in January 2026 gets month number 2.

This counts **calendar months**, not 30-day blocks. A customer who first buys on 30 March and returns on 8 April counts as returning in month 1. That suits monthly reporting, as long as everyone reading the table knows the rule. In SQL Server, `DATEDIFF(month, f.first_order_date, o.order_date)` gives the same answer, because Microsoft's documentation says `DATEDIFF` counts the **month boundaries crossed**, not complete months.

## Step 3: count customers per cohort and month

Now wrap step 2 in a second CTE and count how many customers were active in each cohort and month:

```sql
SELECT cohort_month,
       month_number,
       COUNT(DISTINCT customer_id) AS active_customers
FROM activity
GROUP BY cohort_month, month_number
ORDER BY cohort_month, month_number;
```

Here `activity` is the name of the CTE holding the step 2 query. The full query at the end shows how the pieces fit together.

For the January cohort this returns 4 customers in month 0, 2 in month 1, 2 in month 2 and 1 in month 3.

## Step 4: turn counts into percentages

The month 0 count is the **cohort size**. Divide every later month by it to get a retention percentage. Conditional aggregation, using `MAX(CASE ...)`, turns the month numbers into columns:

```sql
WITH first_orders AS (
    SELECT customer_id,
           MIN(order_date) AS first_order_date
    FROM orders
    WHERE status = 'Complete'
    GROUP BY customer_id
),
activity AS (
    SELECT o.customer_id,
           DATEFROMPARTS(YEAR(f.first_order_date), MONTH(f.first_order_date), 1) AS cohort_month,
           (YEAR(o.order_date) - YEAR(f.first_order_date)) * 12
             + (MONTH(o.order_date) - MONTH(f.first_order_date)) AS month_number
    FROM orders AS o
    JOIN first_orders AS f
      ON f.customer_id = o.customer_id
    WHERE o.status = 'Complete'
),
cohort_counts AS (
    SELECT cohort_month,
           month_number,
           COUNT(DISTINCT customer_id) AS active_customers
    FROM activity
    GROUP BY cohort_month, month_number
)
SELECT cohort_month,
       MAX(CASE WHEN month_number = 0 THEN active_customers END) AS cohort_size,
       MAX(CASE WHEN month_number = 1 THEN 100.0 * active_customers END)
         / MAX(CASE WHEN month_number = 0 THEN active_customers END) AS m1_pct,
       MAX(CASE WHEN month_number = 2 THEN 100.0 * active_customers END)
         / MAX(CASE WHEN month_number = 0 THEN active_customers END) AS m2_pct,
       MAX(CASE WHEN month_number = 3 THEN 100.0 * active_customers END)
         / MAX(CASE WHEN month_number = 0 THEN active_customers END) AS m3_pct
FROM cohort_counts
GROUP BY cohort_month
ORDER BY cohort_month;
```

The result is a **triangle**: each newer cohort has fewer months of history.

[[fig:sql-cohort-triangle]]

Read each row from left to right to see how one group of customers behaves over time. Read down a column to compare cohorts at the same age. If the month 1 figure keeps falling for newer cohorts, something about how you win or welcome new customers has changed.

## Three mistakes that skew the table

**1. Counting orders instead of customers.** Using `COUNT(*)` in step 3 counts rows. Customer B ordered twice in January, so the January cohort size becomes 5 instead of 4, and every percentage in that row shrinks. `COUNT(DISTINCT customer_id)` counts each customer once per month.

**2. Integer division.** If you divide one whole-number count by another, SQL Server's documentation says the result is an integer with **the fractional part truncated**. So 2 / 4 returns 0, not 0.5. Multiplying by `100.0` first, as the query does, forces a decimal result.

**3. Including cancelled orders.** Leave out the `status` filter and customer H's cancelled March order counts as a return visit. The February cohort's month 1 retention jumps from 25% to 50%. Filter on completed orders in **both** CTEs, so cancelled orders affect neither the cohort nor the month number.

## Blank doesn't always mean zero

In the result, the February cohort has no month 3 figure. That's because the data stops at the end of April, and month 3 for February would be May. It hasn't happened yet.

But the query would also show a blank if a month **had** finished and nobody came back, because no row exists to count. To tell the two apart, compare the cohort month with the last date in your data. For a January cohort with data to the end of April, months 1 to 3 are all complete, so a blank there means zero. If you run the query partway through a month, treat the newest column on each row as **incomplete**.

## The bottom line

A cohort retention table shows something a monthly sales total can't: **whether new customers stay**. It needs only `MIN`, `GROUP BY`, a join and some conditional aggregation.

Get three details right: count distinct customers, divide with a decimal, and exclude cancelled orders. Then check blank cells against your data's last date before you report a cohort as lost. Run it monthly, and the trend down each column tells you whether the customers you win today are staying longer than the ones you won last year.
