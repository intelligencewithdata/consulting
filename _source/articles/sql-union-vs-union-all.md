---
slug: insights-sql-union-vs-union-all
title: UNION vs UNION ALL in SQL: stack tables without losing rows
dek: Learn when to use UNION, UNION ALL, INTERSECT and EXCEPT to combine query results, and avoid the duplicate trap that quietly makes totals too low.
category: SQL
author: jayne-carter
audience: training
date: 2026-12-18
---

Sooner or later, every analyst needs to **stack two tables on top of each other**. Shop sales and online orders. This year's data and last year's archive. Leads from two different systems. A join won't do it, because a join puts columns side by side. What you need is a set operator.

SQL gives you two that look almost identical: `UNION` and `UNION ALL`. They differ by one word, but they can give **different row counts and different totals** from the same data. This article shows what each one does, the rules every stacked query must follow, and the mistake that catches beginners most often.

## In short

- `UNION ALL` **keeps every row**. Use it when you are combining transactions, events or anything you will count or add up.
- `UNION` **removes duplicate rows**. Use it when you want a unique list, such as every customer email across two systems.
- Both queries must return the **same number of columns, in the same order**, with compatible data types.
- `INTERSECT` finds rows in **both** results, and `EXCEPT` finds rows in the **first but not the second**.

## The sample data

The examples use two small tables from a business that sells in a shop and online. The column names are different in each table, which is common when data comes from two systems.

```sql
CREATE TABLE shop_sales (
    sale_id        INTEGER,
    sale_date      TEXT,
    customer_email TEXT,
    amount         DECIMAL(10,2)
);

INSERT INTO shop_sales VALUES
(1, '2026-12-01', 'ada@example.com',  25.00),
(2, '2026-12-01', 'ben@example.com',  40.00),
(3, '2026-12-02', 'cara@example.com', 15.00);

CREATE TABLE web_orders (
    order_id   INTEGER,
    order_date TEXT,
    email      TEXT,
    total      DECIMAL(10,2)
);

INSERT INTO web_orders VALUES
(101, '2026-12-01', 'ada@example.com', 25.00),
(102, '2026-12-02', 'dev@example.com', 60.00),
(103, '2026-12-03', 'ben@example.com', 35.00);
```

Notice that Ada spent £25 in the shop **and** £25 online on 1 December. These are two real sales. Keep an eye on them.

## UNION ALL: keep every row

`UNION ALL` runs both queries and puts the second result directly underneath the first:

```sql
SELECT sale_date, customer_email, amount
FROM shop_sales
UNION ALL
SELECT order_date, email, total
FROM web_orders;
```

This returns **six rows**: three from the shop and three from the website. Add up the `amount` column and you get **£200**, which is the correct total.

The column names come from the **first query**. The result has columns called `sale_date`, `customer_email` and `amount`, even though the second query used `order_date`, `email` and `total`. So put any aliases you want in the first query.

## UNION: remove duplicates

Now change one word:

```sql
SELECT sale_date, customer_email, amount
FROM shop_sales
UNION
SELECT order_date, email, total
FROM web_orders;
```

This returns **five rows**. Microsoft's documentation for `UNION` puts it simply: `UNION ALL` "includes duplicates" and `UNION` "excludes duplicates". Ada's two sales have the same date, email and amount, so `UNION` treats them as **one duplicate row** and keeps only one.

[[fig:sql-union-vs-all]]

## The duplicate trap

This is the mistake that matters. Wrap the `UNION` version in a total:

```sql
SELECT SUM(amount) AS total_sales
FROM (
    SELECT sale_date, customer_email, amount FROM shop_sales
    UNION
    SELECT order_date, email, total FROM web_orders
) AS all_sales;
```

The answer is **£175**, not £200. No error, no warning. One of Ada's sales has simply vanished, and the report is £25 short.

The danger grows with real data. A café selling the same coffee to the same loyalty-card holder on the same day, or two identical subscription payments, will look like duplicates once you leave out the ID columns. **If you are going to count or sum the result, use `UNION ALL`.**

## Add a column that says where each row came from

A good habit is to add a **source column** to each query. It tells you where every row came from, and it means rows from different tables can never be mistaken for duplicates:

```sql
SELECT 'Shop' AS channel, sale_date, customer_email, amount
FROM shop_sales
UNION ALL
SELECT 'Online', order_date, email, total
FROM web_orders
ORDER BY sale_date, channel;
```

Two details are worth noticing:

1. **The alias `channel` is only needed in the first query**, because that is where the result takes its column names from.
2. **`ORDER BY` goes once, at the very end**, and sorts the whole combined result. It uses the first query's column names, so it says `sale_date`, not `order_date`. Microsoft's examples mark an `ORDER BY` placed before the `UNION` as incorrect.

With a source column in place, you can summarise by channel using a common table expression (CTE):

```sql
WITH all_sales AS (
    SELECT 'Shop' AS channel, sale_date, customer_email, amount
    FROM shop_sales
    UNION ALL
    SELECT 'Online', order_date, email, total
    FROM web_orders
)
SELECT channel, COUNT(*) AS sales, SUM(amount) AS revenue
FROM all_sales
GROUP BY channel
ORDER BY channel;
```

The result shows three online sales worth £120 and three shop sales worth £80, which adds up to the full £200.

## When UNION is the right choice

`UNION` is not wrong. It is the right tool when you **want a unique list**. For example, to build one mailing list from both systems:

```sql
SELECT customer_email FROM shop_sales
UNION
SELECT email FROM web_orders
ORDER BY customer_email;
```

This returns four emails: Ada, Ben, Cara and Dev. Ada and Ben appear in both tables, but each is listed **once**, which is exactly what you want for a mailing list.

Bear in mind that removing duplicates is extra work for the database, because it has to compare rows. On large tables, `UNION ALL` is usually faster, so use it whenever duplicates are impossible or wanted.

## The column rules

Microsoft's documentation sets out the rules for every query in a `UNION`:

1. **The number and the order of the columns must be the same** in all queries.
2. **The data types must be compatible.** They don't have to be identical, but they must convert to each other. When they differ, the result type follows SQL Server's data type precedence rules.

The first rule catches people out because SQL matches columns **by position, not by name**. Look at this query, where the second half has the date and email swapped:

```sql
SELECT sale_date, customer_email, amount FROM shop_sales
UNION ALL
SELECT email, order_date, total FROM web_orders;
```

In our sample, both columns are text, so the query runs and **emails land in the `sale_date` column**. If the types can't convert, as with a real `DATE` column, SQL Server raises an error instead. Either way, list the columns in the same order and check a few rows of the result.

## INTERSECT and EXCEPT

Two more set operators follow the same column rules. Microsoft's documentation describes both as returning **distinct rows**:

- `INTERSECT` returns rows that appear in **both** results.
- `EXCEPT` returns rows from the **first** result that don't appear in the second.

```sql
-- Customers who bought in the shop and online
SELECT customer_email FROM shop_sales
INTERSECT
SELECT email FROM web_orders;

-- Customers who only bought in the shop
SELECT customer_email FROM shop_sales
EXCEPT
SELECT email FROM web_orders;
```

The first query returns Ada and Ben. The second returns Cara, because she never ordered online.

When you mix operators in one query, SQL Server evaluates **brackets first, then `INTERSECT`, then `EXCEPT` and `UNION` from left to right**. Use brackets to make your intention clear rather than relying on that order.

[[fig:sql-union-choose]]

## The bottom line

`UNION ALL` stacks results and **keeps every row**. `UNION` stacks results and **removes duplicates**. Use `UNION ALL` for anything you will count or add up, and keep `UNION` for unique lists such as mailing lists.

Whichever you use, match the columns by position, put aliases and `ORDER BY` where they belong, and add a source column so you always know where each row came from. Then check the row count against the tables you started with. If the numbers don't add up, a hidden `UNION` is the first place to look.
