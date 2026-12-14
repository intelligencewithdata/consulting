---
slug: insights-power-bi-power-query-cleaning-steps
title: Power Query for beginners: five steps to clean messy data
dek: Fix data types, fill gaps, split columns, unpivot month columns and remove duplicates in Power Query, so your Power BI model starts from clean data.
category: Power BI
author: elijah-parker
audience: training
date: 2026-12-14
---

Most data that reaches Power BI is not ready for a report. A spreadsheet export arrives with merged headings, blank cells, two pieces of information in one column and a separate column for every month. **Power Query** is the tool inside Power BI Desktop that fixes this before the data reaches your model.

This guide walks through five cleaning steps that beginners use again and again. Each one is a button in the Power Query Editor, so you don't need to write any code.

## In short

- Power Query records every change as an **applied step**. It reshapes its own view of the data and **doesn't change the original file**.
- Set **data types** first, and use **Using locale** when UK dates such as 03/04/2026 are read the wrong way round.
- **Fill down** fills gaps, **Split column** separates combined values, and **Unpivot other columns** turns month columns into rows.
- **Remove duplicates** is **case-sensitive**, so tidy text before you rely on it.

## Where Power Query fits

In Power BI Desktop, select **Transform data** on the **Home** tab to open the Power Query Editor. Every change you make appears in the **Applied steps** list, inside the **Query settings** pane on the right.

Microsoft's documentation is clear on an important point: the underlying data **isn't changed**. Power Query adjusts and shapes its own view of the data. Your source spreadsheet or database stays exactly as it was.

Because the steps are recorded, you build the clean-up once. When new data arrives, the same steps are applied again, which is what makes Power Query so useful for regular reports.

[[fig:pbi-pq-steps]]

## Step 1: Check headers and data types

Look at the left side of each column heading. Power Query shows an **icon for the data type**, such as text, whole number or date. A wrong type causes many later problems: numbers that won't add up, or dates that sort like text.

For files such as Excel, CSV and text, Power Query **detects data types automatically**. It bases this on the **first 200 rows** and usually adds two steps called **Promoted headers** and **Changed type**. That is a good start, but check it. A column that only has text further down, for example, can be detected wrongly.

To change a type, right-click the column heading and select **Change type**.

**UK dates need extra care.** Power BI Desktop reads dates using your computer's regional settings by default. If a file uses day/month/year but your settings expect month/day/year, 03/04/2026 becomes 4 March instead of 3 April. To fix it:

1. Right-click the date column heading.
2. Select **Change type**, then **Using locale**.
3. Choose **Date** as the data type and **English (United Kingdom)** as the locale.

## Step 2: Fill down the gaps

Exports from finance and sales systems often show a value once, then leave the rows below it empty until the value changes. That looks tidy in a printed report but breaks totals in Power BI.

**Fill down** solves this. Right-click the column and select **Fill**, then **Down**. Power Query copies each value into the **null** cells below it until it reaches a new value.

[[fig:pbi-pq-fill-down]]

One catch: fill down only replaces **null** values. If the gaps are empty text instead, the column won't change. Use **Replace values** to turn the empty cells into null first, then fill down.

## Step 3: Split combined columns

A column such as "Leeds - North" holds two facts: a city and a region. You can't filter by region until they are separate.

1. Select the column.
2. On the **Home** tab, open **Split column** and choose **By delimiter**. (It is also on the **Transform** tab and the right-click menu.)
3. Enter the delimiter, such as " - ".
4. Choose to split at the **left-most delimiter** or at **each occurrence of the delimiter**.

Power Query names the new columns after the original with a number, such as **Location.1** and **Location.2**. Rename them straight away to something meaningful, like City and Region.

## Step 4: Unpivot month columns into rows

This is the step that most improves a data model. Spreadsheets often have one column per month: Jan, Feb, Mar and so on. It reads well, but Power BI works best with one row per product per month, as we explain in our guide to the star schema.

[[fig:pbi-pq-unpivot]]

To reshape it:

1. Select the columns that **should stay** as they are, such as Product.
2. Right-click and choose **Unpivot other columns**. The command is also on the **Transform** tab.
3. Rename the new **Attribute** column to Month and the **Value** column to Sales.

Why **Unpivot other columns** rather than selecting the month columns? Microsoft's documentation explains that it unpivots every column except the ones you selected. When next month's column appears in the file, it is **picked up and unpivoted** too. If you use **Unpivot only selected columns** instead, a new month column is left unchanged after refresh.

## Step 5: Remove duplicates

Duplicate rows inflate totals. On the **Home** tab, in the **Reduce rows** group, select **Remove rows**, then **Remove duplicates**.

Choose your columns carefully. Select **all columns** to remove only rows that are identical in every field. Select **one column**, such as Invoice Number, to keep one row per invoice.

Two things to know before you trust the result:

- **Power Query is case-sensitive.** "ACME Ltd" and "Acme Ltd" count as different values. Microsoft suggests converting the text to upper or lower case first if case shouldn't matter.
- Power Query **doesn't guarantee which duplicate it keeps**. If the rows differ in other columns, decide which one you want and sort or filter for it deliberately.

To see the problem before removing it, **Keep rows**, then **Keep duplicates** shows only the repeated rows.

## Keep your applied steps readable

Every step above adds a line to **Applied steps**. Microsoft notes that all query steps are carried out **in the order they appear**, so order matters. Unpivoting before you fill down, for example, gives a different result.

A few habits help:

- **Rename steps** by right-clicking and selecting **Rename**. "Unpivoted months" means more than "Unpivoted Other Columns".
- **Check the data after each step** by selecting it in the list.
- **Delete carefully.** Later steps may depend on a column an earlier step created.

Microsoft's [Applied steps guide](https://learn.microsoft.com/en-us/power-query/applied-steps) shows the pane and its right-click menu.

## The bottom line

Clean data is the foundation of every good Power BI report, and Power Query is where that cleaning happens. Set your data types first, with the UK locale for dates. Then fill down gaps, split combined columns, unpivot month columns with **Unpivot other columns**, and remove duplicates with case in mind.

Do it once in Power Query and the same steps run again with fresh data. That saves time each month and makes your numbers easier to trust.
