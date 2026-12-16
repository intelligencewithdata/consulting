---
slug: insights-fabric-sql-endpoint-missing-table
title: Missing table in your Fabric SQL analytics endpoint? Six fixes
dek: Your notebook wrote the table, but T-SQL can't see it. How the SQL analytics endpoint finds lakehouse tables, the six common reasons one goes missing, and how to fix each.
category: Microsoft Fabric
author: thomas-forrester
audience: training
date: 2026-12-16
---

You load some data into a Fabric lakehouse with a notebook, switch to the **SQL analytics endpoint** to query it with T-SQL, and the table isn't there. Or it is there, but it shows yesterday's rows. This is one of the most common stumbling blocks for people learning Fabric.

The good news is that the cause is almost always one of a small number of things. This guide explains how the endpoint discovers your tables, then walks through six reasons a table goes missing and what to do about each one.

## In short

- The SQL analytics endpoint only shows **Delta tables** in the lakehouse's **Tables** area. Files in the **Files** area never appear.
- A background process called **metadata sync** reads each table's Delta log and updates the endpoint's SQL tables. It is automatic, but not always instant.
- You can force a sync with the **Refresh** button in the endpoint's Explorer, or with a T-SQL procedure on endpoints that use **new metadata sync**.
- The endpoint is **read-only**: to fix the data itself, go back to Spark, a pipeline or a dataflow.

## How the endpoint finds your tables

Every lakehouse gets a SQL analytics endpoint automatically when it is created. You don't import anything into it. Instead, Microsoft describes a **metadata sync** background process that "reads the Delta logs from the /Tables folder in OneLake and keeps the SQL schema up to date".

So the endpoint is a **read-only T-SQL view over your Delta tables**. When Spark creates or changes a Delta table, metadata sync notices and updates the matching SQL table. Anything that isn't a Delta table in the Tables area is invisible to it.

[[fig:fabric-endpoint-sync]]

Keep that picture in mind, because each of the six fixes below is about one step in it: the data is in the wrong place, in the wrong format, or the sync hasn't caught up.

## Fix 1: the data is in Files, not Tables

A lakehouse has two areas. **Tables** holds managed Delta tables. **Files** holds anything else: CSV, JSON, Parquet, images. Microsoft's documentation is clear that tables referencing data in the **/files** folder aren't exposed in the SQL analytics endpoint.

If you uploaded a CSV, it is a file, not yet a table. Load it into a table first. For CSV and Parquet files, the lakehouse offers a **Load to tables** option that writes a Delta table for you (table names must use lowercase letters, numbers and underscores only). Or write it with Spark in a notebook:

```python
df = spark.read.option("header", True).csv("Files/sales.csv")
df.write.format("delta").mode("overwrite").saveAsTable("sales")
```

## Fix 2: the table isn't in Delta format

Even in the Tables area, the endpoint only discovers **Delta** tables. Microsoft states that Parquet, CSV and other formats can't be queried through the endpoint, and that data "should be in Delta Parquet format to be autodiscovered".

If a notebook wrote plain Parquet with `df.write.parquet(...)`, rewrite it as a Delta table with `format("delta")` and `saveAsTable`, as above, or use **Load to tables**. Microsoft says Delta Lake is the default table format in a Fabric lakehouse, but stating `format("delta")` explicitly makes the intent obvious to the next person.

## Fix 3: it's an external table created with Spark

If you used Spark SQL to create an **external** Delta table that points at a folder outside Tables, the endpoint won't see it. Microsoft says external Delta tables created with Spark code aren't visible, and suggests a **shortcut in the Tables section** instead.

A OneLake shortcut in Tables that points at a Delta table elsewhere does appear in the endpoint. That is usually the cleanest way to reuse data from another lakehouse without copying it.

## Fix 4: the sync hasn't caught up yet

Sometimes the table is fine and the endpoint is simply behind. Microsoft describes two versions of metadata sync. The newer one, **new metadata sync**, aims to make data available "within seconds" of it landing, using periodic background checks plus an on-demand check when a query arrives. Older endpoints may still use the **legacy** version, and Microsoft doesn't publish a fixed delay for it.

You can force a sync in three ways:

1. **In the portal.** Open the SQL analytics endpoint and select the **Refresh** icon in the Explorer toolbar. This is the quickest fix while you're learning.
2. **With T-SQL**, on endpoints that use new metadata sync, refresh a single table:

```sql
EXEC sys.sp_dw_refresh_ext_table "dbo.sales";
```

3. **With the REST API.** Microsoft provides a "Refresh SQL analytics endpoint metadata" API, which can target specific tables. Microsoft suggests the API when the **schema** has changed, and the stored procedure for data-only changes.

Then check the data is current. This query works on the endpoint and in any SQL database:

```sql
SELECT COUNT(*)        AS row_count,
       MAX(order_date) AS latest_order
FROM dbo.sales;
```

If the latest date matches what your notebook just wrote, the sync has caught up.

## Fix 5: the schema name clashes with a system name

In a lakehouse with schemas, you choose schema names yourself. Microsoft notes that schemas whose names conflict with **system schemas** (such as `sys` or `information_schema`) or with **database roles** (such as `db_owner` or `db_datareader`) aren't supported, and tables under them "will fail to sync".

Rename the schema to something descriptive, such as `sales` or `finance`, and the tables should appear after the next sync.

## Fix 6: the table appears, but a column is missing

If the table is there but a column isn't, the cause is usually the data type or a Delta feature. Microsoft says some columns in Spark Delta tables "might not be available" in the endpoint, because types are mapped to T-SQL types. It also notes that **Delta column mapping by ID** isn't supported, and that column mapping by name is in preview.

Long text is another catch. `varchar(max)` is only supported on endpoints with new metadata sync. On older endpoints, text is truncated to **8 KB**. If a column looks cut short, that is the likely reason.

[[fig:fabric-endpoint-checklist]]

## A quick routine when a table goes missing

When you're stuck, work through these steps in order:

1. **Check the lakehouse explorer.** Is the table under **Tables**, with a normal table icon, rather than under Files?
2. **Check the format.** Was it written with `format("delta")` or `saveAsTable`?
3. **Check the schema name.** Is it a reserved name such as `sys` or `db_owner`?
4. **Select Refresh** in the SQL analytics endpoint's Explorer toolbar.
5. **Run a freshness query** such as the one above to confirm the latest rows have arrived.

Microsoft's [metadata sync guide](https://learn.microsoft.com/en-us/fabric/data-engineering/sql-analytics-endpoint-metadata-sync) shows where the Refresh button sits, and the [SQL analytics endpoint overview](https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-sql-analytics-endpoint) lists the current limitations.

## The bottom line

The SQL analytics endpoint doesn't store your data; it reads the **Delta tables in your lakehouse's Tables area** through metadata sync. When a table goes missing, ask three questions: is it in **Tables**, is it **Delta**, and has the **sync caught up**?

Most of the time, loading the file into a table or selecting **Refresh** solves it. Learning this routine early will save you a lot of confused searching once you start building real reports on Fabric.
