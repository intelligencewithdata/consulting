---
slug: insights-fabric-mirroring
title: Mirroring in Microsoft Fabric: live database data without pipelines
dek: What Fabric mirroring does, which databases it supports, what it costs to run, and when it beats building your own pipelines.
category: Microsoft Fabric
author: jayne-carter
audience: consulting
date: 2026-12-09
---

Most businesses run on an operational database: the system behind your orders, stock, bookings or customer records. Reporting straight from that database is risky, because heavy queries can slow down the system your staff rely on. So the usual answer is to **copy the data somewhere else** with nightly extracts or pipelines, and accept that reports are a day behind.

Microsoft Fabric has a simpler option for many of these databases: **mirroring**. Once it is set up, Fabric keeps a copy of your database in OneLake up to date on its own, close to real time. This guide explains what mirroring does, what it costs to run, and when it is the right choice for your business.

## In short

- **Mirroring** continuously replicates data from a supported database into **OneLake**, Fabric's single data lake, in near real time.
- The mirrored data lands as **Delta tables** with a **SQL analytics endpoint**, so Power BI, T-SQL and notebooks can use it straight away.
- Microsoft says the **background replication is free** and doesn't consume capacity. Querying the mirrored data uses your capacity as normal.
- Mirroring suits **reporting on live operational data**. If the data needs heavy reshaping first, you still transform it after it arrives.

## What mirroring does

Microsoft describes mirroring as a **low-cost and low-latency** way to bring data from different systems into one analytics platform. You choose a source database and the tables you want, and Fabric **continuously replicates** them into OneLake.

There is no pipeline to design and no refresh schedule to manage. After the first full copy, Fabric keeps applying the **changes** made in the source, so new and updated rows appear in Fabric shortly after they happen. How quickly depends on things such as the volume of changes, network speed and, for on-premises sources, the gateway machine.

[[fig:fabric-mirroring-flow]]

Your reports read from the **mirrored copy**, not from the live system. That is the main benefit for a business: up-to-date numbers without putting reporting load on the database that runs your operations.

## Three kinds of mirroring

Microsoft's documentation describes three types. Most businesses only need the first.

1. **Database mirroring** replicates whole databases and tables into OneLake. This is the option for systems such as SQL Server and Azure SQL Database.
2. **Metadata mirroring** synchronises catalog names, schemas and tables **without physically moving the data**. It uses shortcuts instead, and Microsoft lists Azure Databricks as an example source.
3. **Open mirroring** lets developers or software vendors write change data directly into a mirrored database in Fabric, using the open Delta Lake table format. It is useful when a source isn't supported out of the box.

## Which databases you can mirror

Microsoft's list of mirroring sources includes:

- **Azure SQL Database** and **Azure SQL Managed Instance**
- **SQL Server**, including on-premises servers
- **Azure Cosmos DB**
- **Azure Database for PostgreSQL**
- **Snowflake** and **Google BigQuery**
- **Oracle** and **SAP**
- **Fabric SQL database**

Some sources on the list are marked as **preview**, and the list changes over time. Check [Microsoft's mirroring overview](https://learn.microsoft.com/en-us/fabric/mirroring/overview) for the current status of your source before you plan a project around it. We would not build anything important on a preview feature without a fallback.

## What you get in Fabric

When you mirror a database, Fabric creates a **mirrored database** item in your workspace, with its data stored in **Delta Lake format** in OneLake. Alongside it, Fabric creates a **SQL analytics endpoint**.

That endpoint gives you a **read-only** view of the mirrored tables through T-SQL. You can't change the mirrored data through it, but you can:

- create **views**, inline table-valued functions and stored procedures on top of the data
- run **cross-database queries** that join mirrored tables with warehouses and lakehouses in the same workspace
- manage who can see what with permissions

For reporting, Microsoft confirms you can use **Direct Lake mode** in Power BI with mirrored databases, and you can work with the data in **Spark notebooks** too. You can also **share** a mirrored database with people without giving them access to the whole workspace.

## What mirroring costs to run

This is where mirroring is unusually generous. Microsoft's documentation states three things.

1. **Replication is free.** The background compute that copies data into OneLake is free and doesn't consume your capacity.
2. **Storage is free up to a limit.** You get **one terabyte of mirroring storage for every capacity unit (CU)** you buy. Microsoft's example: an F64 capacity includes 64 TB of free storage, used only for mirroring.
3. **Using the data is charged as normal.** Queries from SQL, Power BI or Spark draw on your capacity at regular rates.

[[fig:fabric-mirroring-cost]]

One catch matters for smaller businesses that **pause** their Fabric capacity to save money. Microsoft says a **running capacity is required** for mirroring. While the capacity is paused, no data is replicated, and mirroring storage is billed during that time.

There are also optional **extended capabilities**: a Delta **change data feed**, which tracks row-level inserts, updates and deletes, and mirroring of **views**. These are billed on usage, while mirroring without them remains free.

## Mirroring SQL Server: what to plan for

Many small and mid-sized businesses still run SQL Server, so here is what Microsoft's documentation says to plan for.

1. **Check your version.** SQL Server 2016 to 2022 are supported, and mirroring uses the **Change Data Capture (CDC)** feature to pick up changes. SQL Server 2025 uses a newer **Fabric mirroring change feed** and needs a connection to **Azure Arc**. Microsoft lists some limits for 2025, for example on Linux and on Azure virtual machines.
2. **Plan the network route.** If your SQL Server sits behind a firewall, you set up an **on-premises data gateway** or a **virtual network data gateway** so Fabric can reach it.
3. **Watch the transaction log.** Microsoft notes that long-running transactions can make the transaction log fill up more than usual. Your database administrator should keep an eye on log size after you turn mirroring on.
4. **Read the limitations page.** Microsoft keeps a separate page of limitations for SQL Server mirroring. Check your tables against it before you start.

## When mirroring is the right choice

Mirroring is a strong fit when:

- you want **near real-time reporting** on an operational database
- you are tired of maintaining **nightly extracts** that break or run late
- you want to take **reporting load off** a busy production system
- your source is on Microsoft's supported list

It is less suitable when the data needs **significant cleaning or combining** before it is useful. Mirroring gives you a faithful copy, not a finished model. In a medallion setup, the mirrored tables become your raw layer, and you still build cleaned and business-ready tables on top. If your source isn't supported, pipelines, Dataflow Gen2 or open mirroring are the alternatives.

## The bottom line

Fabric mirroring turns "copy the database every night" into a **continuous, low-maintenance feed** of your operational data into OneLake. The replication itself is free, storage is free up to a generous limit, and you pay for capacity only when people actually use the data.

Our advice is to **start with one database and one important report**. Check the source is supported and not in preview, keep your capacity running, and model the mirrored data properly before the whole business relies on it.
