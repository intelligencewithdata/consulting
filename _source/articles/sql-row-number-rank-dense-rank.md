---
slug: insights-sql-row-number-rank-dense-rank
title: ROW_NUMBER, RANK or DENSE_RANK? How ties change your SQL results
dek: Three SQL ranking functions look alike until two rows tie. See what each one does with a tie, how to get the top N per group, and which to choose.
category: SQL
author: elijah-parker
audience: training
date: 2026-12-04
---

Sooner or later, every analyst is asked for a "top three": the best-selling products, the biggest customers, the highest-performing sales team members. SQL gives you three functions for this, `ROW_NUMBER`, `RANK` and `DENSE_RANK`, and on most data they return exactly the same numbers.

The difference only shows up when **two rows tie**. That is also when picking the wrong function quietly leaves someone out of a leaderboard, or puts a different person in it each time the query runs.

## In short

- `ROW_NUMBER` gives **every row a different number**, even when values tie. Which tied row comes first isn't guaranteed unless you add a tie-breaker.
- `RANK` gives tied rows **the same rank, then skips** numbers: 1, 2, 2, 4.
- `DENSE_RANK` gives tied rows **the same rank with no gaps**: 1, 2, 2, 3.
- You can't filter on a ranking function in `WHERE`, so **rank in a CTE first, then filter** the result.

## The sample data

The examples use a table of sales totals for eight salespeople across two regions:

```sql
sales_totals (salesperson, region, sales)
```

In the North region, Amira has 9,000 in sales, Ben and Chloe both have 7,500, and Dev has 6,000. In the South region, Ella and Femi both have 8,000, Grace has 5,000 and Hari has 4,000. The ties are deliberate.

## The three functions side by side

All three are **window functions**. They work out a number for each row by looking at other rows, set out in the `OVER` clause. The `ORDER BY` inside `OVER` decides what "first" means. Microsoft's documentation says this `ORDER BY` is **required** for all three.

Here are the North salespeople ranked by sales, using all three functions at once:

```sql
SELECT salesperson,
       sales,
       ROW_NUMBER() OVER (ORDER BY sales DESC) AS row_num,
       RANK()       OVER (ORDER BY sales DESC) AS rank_num,
       DENSE_RANK() OVER (ORDER BY sales DESC) AS dense_num
FROM sales_totals
WHERE region = 'North'
ORDER BY sales DESC, salesperson;
```

[[fig:sql-ranking-ties]]

Ben and Chloe both have 7,500, and each function treats them differently:

1. **ROW_NUMBER** numbers every row 1, 2, 3, 4. Ben and Chloe get different numbers even though their sales are the same.
2. **RANK** gives Ben and Chloe both 2. Dev gets 4, because two people are ahead of him in second place. Microsoft's documentation notes that `RANK` therefore "doesn't always return consecutive integers".
3. **DENSE_RANK** also gives Ben and Chloe both 2, but Dev gets 3. The documentation describes this as ranking "with no gaps in the ranking values".

## The hidden problem with ROW_NUMBER

In the example above, who gets number 2 and who gets number 3: Ben or Chloe? **The database doesn't promise either.**

Microsoft's documentation for SQL Server says there is no guarantee that `ROW_NUMBER` numbers the rows the same way each time, unless the values you order by are unique. With a tie, Ben might be 2 today and 3 tomorrow. If you keep "row 2" for a report, the name on it can change without anyone touching the query.

The fix is a **tie-breaker**: add a second column to the `ORDER BY` so no two rows are ever equal. A unique column such as an ID is the safest choice. Here the name is enough, because every salesperson's name is different:

```sql
SELECT salesperson,
       sales,
       ROW_NUMBER() OVER (ORDER BY sales DESC, salesperson) AS row_num
FROM sales_totals
WHERE region = 'North'
ORDER BY row_num;
```

Now Ben is always 2 and Chloe is always 3. Choose a tie-breaker you can explain to the business, such as "alphabetical".

## Top N in each group

The most common use for these functions is the **top N per group**: the top two salespeople in each region, the three latest orders per customer, the best-selling product in each category.

Two parts of the query do the work:

1. `PARTITION BY region` makes the ranking **restart at 1 for each region**, as if each region were its own table.
2. A CTE (a named subquery, written with `WITH`) works out the rank first. The outer query then keeps only the rows you want.

You need the CTE because you **can't use a window function in `WHERE`**. SQL works out `WHERE` before it reaches the `SELECT` step where window functions are calculated. Our article on [SQL order of execution](insights-sql-order-of-execution.html) explains that order.

```sql
WITH ranked AS (
    SELECT salesperson,
           region,
           sales,
           RANK() OVER (
               PARTITION BY region
               ORDER BY sales DESC
           ) AS rank_num
    FROM sales_totals
)
SELECT region, salesperson, sales, rank_num
FROM ranked
WHERE rank_num <= 2
ORDER BY region, rank_num, salesperson;
```

[[fig:sql-ranking-top-n]]

Look at what happens with the ties. **North returns three people**, because Ben and Chloe share second place and both have a rank of 2. **South returns two people**, Ella and Femi, who share first place. Grace has a rank of 3, not 2, because `RANK` skips a number after a tie, so she isn't included.

Swap `RANK` for `ROW_NUMBER` (with a tie-breaker) and you always get exactly two rows per region. In North, Chloe drops out simply because of the tie-breaker. Neither answer is wrong. They answer **different questions**, which is why the choice matters.

## Top N values with DENSE_RANK

Sometimes the question is about values rather than people: "who has the **three highest sales figures**?" That is a job for `DENSE_RANK`, because it counts distinct values without gaps:

```sql
WITH ranked AS (
    SELECT salesperson,
           sales,
           DENSE_RANK() OVER (ORDER BY sales DESC) AS dense_num
    FROM sales_totals
)
SELECT salesperson, sales, dense_num
FROM ranked
WHERE dense_num <= 3
ORDER BY dense_num, salesperson;
```

This returns five people: Amira on 9,000, Ella and Femi on 8,000, and Ben and Chloe on 7,500. Those are the three highest figures, with everyone who reached them. With `RANK`, the same filter would stop at Ella and Femi, because the next rank after 2, 2 is 4.

## Which one should you use?

Start with the question the business is actually asking, then pick the function that matches it.

[[fig:sql-ranking-choose]]

- **Exactly N rows, no more** (one latest order per customer, removing duplicates, paging through results): use `ROW_NUMBER` with a tie-breaker.
- **A fair leaderboard** where tied people share a place and the next place reflects how many are ahead (like a sports table): use `RANK`.
- **The top N distinct values**, including everyone who reached them: use `DENSE_RANK`.

If you aren't sure, run all three side by side on your real data. Any row where the three columns differ shows exactly where your choice changes the answer.

## A note on different databases

The ranking syntax is the same in SQL Server, Azure SQL, the Warehouse in Microsoft Fabric, PostgreSQL, MySQL 8 and SQLite. Only row limits differ: SQL Server uses `SELECT TOP 5` where the others use `LIMIT 5`. Neither handles ties for you, which is another reason to rank first and filter on the rank.

## The bottom line

The three functions only disagree when values tie, but real data is full of ties.

**Decide what should happen to a tie before you write the query.** Use `ROW_NUMBER` with a tie-breaker when you need exactly N rows, `RANK` when tied rows should share a place, and `DENSE_RANK` when you want the top N values. Then rank in a CTE and filter in the outer query, and your "top three" will mean the same thing every time it runs.
