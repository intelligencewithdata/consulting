---
slug: insights-power-bi-relationships
title: Relationships in Power BI: how filters flow between your tables
dek: A beginner's guide to model relationships: one-to-many, cross filter direction, active and inactive relationships, and a checklist for when the numbers look wrong.
category: Power BI
author: jayne-carter
audience: training
date: 2026-12-28
---

You add a slicer for region, click "North", and the sales figure doesn't move. Or every row in a table visual shows exactly the same total. Nine times out of ten, the formula is fine. The problem is a **relationship**.

Relationships are the lines between tables in Power BI's model view. They decide whether a filter on one table reaches another, and in which direction. This guide explains how they work in plain English, with diagrams, so you can read a model diagram and fix the common problems yourself.

## In short

- A relationship lets a **filter on one table flow to another**, usually from a lookup table (such as Customer) to a table of transactions (such as Sales).
- **One-to-many** is the most common type: each customer appears once on one side and many times on the other.
- The **cross filter direction** (the arrow on the line) shows which way filters flow. Use **Single** unless you have a clear reason not to.
- Only **one active relationship** can connect two tables. Others are inactive (dashed) and can be switched on inside a measure with **USERELATIONSHIP**.

## What a relationship does

Picture two tables. **Customer** has one row per customer, with their name and region. **Sales** has one row per sale, with a customer key, a date and an amount. Both tables share a column: the customer key.

A relationship joins those two columns. When you filter Customer to "Region = North", Power BI finds the North customer keys and **passes the filter along the relationship** to Sales. Only North's sales are then added up.

Without the relationship, the filter has nowhere to go. Sales is not filtered, so every region shows the grand total. That is why "the same number on every row" is the classic sign of a missing or broken relationship.

[[fig:pbi-rel-filter-flow]]

## Cardinality: one-to-many and the others

**Cardinality** describes how many matching rows each side can have. Microsoft lists four options:

- **One-to-many (1:\*)** and **many-to-one (\*:1)**: the same thing seen from opposite ends. Microsoft describes these as the most common types.
- **One-to-one (1:1)**: both columns hold unique values.
- **Many-to-many (\*:\*)**: both columns can hold duplicates.

The **"one" side** must contain unique values. If a refresh tries to load a duplicate key into a "one" side column, Microsoft's documentation notes that **the entire refresh fails**. So a duplicated customer in your Customer table is not a small issue; it can stop the model loading.

The columns on each side should also have **the same data type**. Power BI will let you relate a text column to a whole number column, but filters won't find matches to pass along. Fix the type in Power Query first.

If your model follows a star schema, almost every relationship should be one-to-many: a lookup table on the "one" side and a transactions table on the "many" side.

## Cross filter direction: which way filters flow

Each relationship has a **cross filter direction**, shown as an arrow on the line in model view.

- **Single**: filters flow one way, from the "one" side to the "many" side. Customer filters Sales, but Sales does not filter Customer.
- **Both**: filters flow in both directions.

One-to-one relationships are always set to Both; you can't change them. For one-to-many relationships you choose.

It is tempting to set everything to Both "just in case". Microsoft's guidance is the opposite: it recommends you **minimise bi-directional relationships**, because they can slow queries and give report users confusing results. They can also create **ambiguous paths**, where a filter could reach a table by more than one route.

Microsoft lists a few cases where filtering in both directions is useful. A many-to-many design with a bridging table needs it so filters can cross the bridge. For questions like "how many customers bought this product?", it suggests switching on Both **only inside a measure**, using `CROSSFILTER`, so the rest of the model keeps single-direction relationships:

```dax
Customers Who Bought =
CALCULATE (
    COUNTROWS ( Customer ),
    CROSSFILTER ( Sales[CustomerKey], Customer[CustomerKey], Both )
)
```

With a product selected, this counts only the customers who have a sale of that product. The relationship itself stays Single for every other visual.

## Active and inactive relationships

A Sales table often has more than one date: an **order date** and a **ship date**. Both can relate to your Date table, but there can only be **one active filter path** between two tables.

In model view, an **active relationship is a solid line** and an **inactive relationship is a dashed line**. Slicers and visuals use the active one. Say the active relationship uses order date: a month slicer then filters sales by the month they were ordered.

To report by ship date instead, you don't need a second Date table. You can switch on the inactive relationship for a single measure with `USERELATIONSHIP`:

```dax
Sales by Ship Date =
CALCULATE (
    [Total Sales],
    USERELATIONSHIP ( Sales[Ship Date], 'Date'[Date] )
)
```

Three things to know about USERELATIONSHIP, from Microsoft's documentation:

1. The relationship must **already exist** in the model. USERELATIONSHIP doesn't create one; it uses the relationship between the two columns you name.
2. It only works inside functions that take a filter argument, such as **CALCULATE** or **CALCULATETABLE**.
3. While the measure is evaluated, the relationship you name is used in place of the usual active one.

[[fig:pbi-rel-active-inactive]]

## Blank rows: when keys don't match

Sometimes a visual shows a row labelled **(Blank)** with some sales against it. This happens when the "many" side holds a key that doesn't exist on the "one" side, for example a sale for customer 105 when the Customer table stops at 104.

Power BI doesn't reject those sales. Instead, it adds a **blank virtual row** to the "one" side table to catch them. Microsoft calls these **unknown members**: they show a referential integrity problem, where some keys have nothing to match.

The fix is in the data, not the report. Add the missing customers, or correct the keys in the source or in Power Query, so every sale points to a real customer.

## When the numbers look wrong: a checklist

Microsoft's relationship troubleshooting guidance boils down to a short list of checks. Open model view and work through them in order:

1. **Is there a relationship at all?** Look for a line between the two tables.
2. **Is it active?** A dashed line won't pass filters from slicers or visuals.
3. **Does the arrow point the right way?** Filters must be able to flow from the table you filter to the table you add up.
4. **Are the right columns related?** A ProductID joined to a CustomerID still draws a line, but the results are wrong.
5. **Do the data types match?** Text keys on one side and number keys on the other find no matches.

[[fig:pbi-rel-checklist]]

To check or change a relationship, double-click the line in model view, or open **Manage relationships** from the Modeling tab.

When Power BI Desktop loads several tables at once, it also tries to **detect relationships for you**, and only creates them when it is confident of a match. Always review what it created rather than assuming it is right.

## The bottom line

Relationships are what make a slicer on one table change the numbers in another. Keep them simple: one-to-many from lookup tables to transaction tables, **Single** direction by default, and unique, correctly typed keys on the "one" side.

When you need something different, such as reporting by a second date or counting customers by product, use **USERELATIONSHIP** or **CROSSFILTER** inside a measure instead of changing the model for every visual. And when the numbers look wrong, check the lines before you rewrite the DAX.
