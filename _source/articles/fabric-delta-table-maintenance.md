---
slug: insights-fabric-delta-table-maintenance
title: Delta table maintenance in Fabric: OPTIMIZE and VACUUM explained
dek: Why lakehouse tables in Microsoft Fabric slow down over time, what OPTIMIZE, V-Order and VACUUM each do, and how to run them from the lakehouse or a notebook.
category: Microsoft Fabric
author: efua-angela
audience: training
date: 2026-12-30
---

You build a lakehouse in Microsoft Fabric, schedule a pipeline to load new data every hour, and connect a Power BI report. For the first few weeks everything feels quick. Then queries start taking longer, even though the amount of data has barely grown.

The usual reason is not the data itself but the **files** underneath it. Lakehouse tables in Fabric are **Delta tables**, and Delta tables need a little housekeeping. This guide explains, in plain English, why that housekeeping matters and how to do it with two commands: **OPTIMIZE** and **VACUUM**.

## In short

- Every load adds new files to a Delta table, so frequent small loads leave **lots of small files**, which make reads slower.
- **OPTIMIZE** combines small files into fewer, larger ones. You can also apply **V-Order**, which helps Power BI Direct Lake reports.
- **VACUUM** deletes old files the table no longer uses. It saves storage but **doesn't make queries faster**.
- You can run both from the lakehouse with a few clicks, or in a notebook with Spark SQL. A **Fabric warehouse** handles this for you.

## What a Delta table really is

A Delta table looks like one table, but on disk it is a folder of **Parquet files** plus a **transaction log**. The log records which files make up the current version of the table.

When you add, update or delete rows, Delta doesn't edit the existing files. It writes new files and records the change in the log. This is what makes features like viewing earlier versions of a table ("time travel") possible.

It also means two kinds of clutter build up over time:

1. **Small files.** Each load writes its own files, so a table loaded every hour gains new files every hour.
2. **Old files.** Files replaced by an update or delete stay on disk, because older versions of the table still point to them.

OPTIMIZE deals with the first kind. VACUUM deals with the second.

## The small files problem

Microsoft's documentation is direct about this: **repeated ingestion jobs can create many small files**, and even append-only tables that perform well at first can build up enough small files to affect **Spark, the SQL analytics endpoint, Direct Lake** and other tools that read the table.

The reason is overhead. Every file a query touches has to be found, opened and read. A table split into hundreds of small files makes each query do far more of that work than the same data in a handful of larger files.

[[fig:fabric-delta-small-files]]

A useful warning sign from Microsoft's guidance: the **number of files grows faster than the size of the table**.

## OPTIMIZE: combine small files

**OPTIMIZE** rewrites a table's small files into fewer, larger files. This is often called **compaction**. The rows don't change, so your results stay the same, but reads have far fewer files to deal with.

Microsoft's advice is to run OPTIMIZE **after large batch loads**, or whenever small files start to build up and slow down reads.

### Adding V-Order

When you run OPTIMIZE you can also apply **V-Order**, an optimisation of how the Parquet files are written. Microsoft says it has **about a 15% impact on average write times** and can give **up to 50% more compression**.

V-Order matters most for **Power BI Direct Lake**. For tables written by Spark that Direct Lake reports read, Microsoft recommends enabling V-Order. It also advises **not** enabling it solely for Spark or SQL analytics endpoint performance, so you don't need it on every table.

## VACUUM: remove files you no longer need

**VACUUM** deletes files that are no longer part of the table and are older than a **retention period**. In Fabric the default retention period is **seven days**.

This is the trade-off to understand. Those old files are what let you look at earlier versions of a table. Once VACUUM removes them, you can't go back to versions that relied on them. Microsoft warns that a **shorter retention period reduces time-travel history** and can affect other jobs reading or writing the table at the same time.

To protect you, maintenance requests from the Fabric portal and API **fail by default** if you ask for a retention period under seven days. Unless you have a specific reason and understand the impact, keep the default.

Also remember that VACUUM **reclaims storage but doesn't improve the file layout**. If queries are slow, OPTIMIZE is the command that helps.

[[fig:fabric-delta-maintenance-options]]

## Run maintenance from the lakehouse

The simplest way to maintain one table is from the lakehouse itself. These steps follow Microsoft's guide, which shows the screen.

1. Open your lakehouse and find the table under **Tables** in the explorer.
2. Right-click the table (or select its **…** menu) and choose **Maintenance**.
3. In the **Run maintenance commands** dialog, switch on **OPTIMIZE**. Tick **Apply V-order** if Direct Lake reports use this table.
4. Switch on **VACUUM** if you also want to remove old files, and keep the retention period at seven days or more.
5. Select **Run now**.
6. Check progress in the **Notifications** pane, or in the **Monitoring hub**, where the run appears as a **TableMaintenance** activity.

The dialog also offers a third option that tidies up the extra files left by row-level deletes; [Microsoft's table maintenance guide](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-table-maintenance) explains it. Maintenance works on **Delta tables only**; older Hive-style tables in other formats aren't supported.

To run maintenance on a schedule instead, Microsoft provides a **Lakehouse Maintenance activity** for pipelines, which is in **preview** at the time of writing and covers OPTIMIZE (with optional V-Order) and VACUUM.

## Run maintenance in a notebook

If you're comfortable with notebooks, you can run the same commands with **Spark SQL** in a notebook attached to the lakehouse. Replace `sales_orders` with your table name.

First, see how many files the table has and how large it is:

```sql
DESCRIBE DETAIL sales_orders;
```

The result includes the table's file count and size in bytes, so you can see whether small files are building up.

Then compact the table and remove old files:

```sql
OPTIMIZE sales_orders;

VACUUM sales_orders;
```

Finally, check what has been done to the table over time:

```sql
DESCRIBE HISTORY sales_orders;
```

The history lists each operation, including loads, OPTIMIZE and VACUUM runs, so it's a quick way to confirm maintenance is happening.

## How often to run it

There's no single right schedule. Microsoft's guidance gives a sensible starting point:

- Run **OPTIMIZE** after major loads or updates, or when you notice many small files and slower reads.
- Run **VACUUM** on a regular cadence, **such as weekly**, or after major compaction runs.

For tables written by Spark, Microsoft also recommends turning on **auto compaction** as the default approach, so small files are combined as part of normal writes. Manual OPTIMIZE then becomes an occasional tidy-up rather than a constant chore.

## What about the Fabric warehouse?

If your data lives in a **Fabric warehouse** rather than a lakehouse, you can mostly skip this article. Microsoft states that **Fabric Data Warehouse automatically manages compaction and other maintenance**, and V-Order is on by default.

This is one of the practical differences between the two, and worth weighing when you choose where to store data. Our [lakehouse vs warehouse guide](insights-fabric-lakehouse-vs-warehouse.html) covers the other differences.

## The bottom line

Delta tables slow down for a simple reason: **too many small files**. **OPTIMIZE** fixes that by combining them, and **V-Order** is worth adding for tables behind Direct Lake reports. **VACUUM** clears out old files to save storage, but keep its seven-day default unless you're sure you won't need older versions.

Learn to read `DESCRIBE DETAIL` and `DESCRIBE HISTORY`, run maintenance after big loads, and your lakehouse will stay as quick in month six as it was in week one.
