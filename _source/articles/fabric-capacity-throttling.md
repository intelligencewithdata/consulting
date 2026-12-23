---
slug: insights-fabric-capacity-throttling
title: Fabric capacity throttling explained: why reports slow down and fail
dek: What bursting, smoothing and throttling mean in Microsoft Fabric, how to spot them in the Capacity Metrics app, and what to do before your users notice.
category: Microsoft Fabric
author: elijah-parker
audience: consulting
date: 2026-12-23
---

A business moves its reporting onto Microsoft Fabric, everything runs well for a few weeks, and then one morning reports crawl. Pages take an extra 20 seconds to load, or fail with a message saying the organisation's capacity has exceeded its limits. Nothing is broken. The capacity is **throttling**.

Throttling is Fabric's way of protecting a shared capacity when it has been asked to do more work than it was sized for. It is predictable once you understand the rules. This guide explains those rules in plain English, how to see what is happening, and the practical options for fixing it.

## In short

- A Fabric capacity can **burst** above its size for short periods, and Fabric **smooths** that extra usage over the following minutes or hours.
- If too much usage builds up, Fabric **throttles** in stages: first it **delays** report requests, then **rejects** them, and finally rejects **background jobs** such as refreshes too.
- The **Microsoft Fabric Capacity Metrics app** shows how close you are to each stage.
- The usual fixes are to **optimise heavy items**, **scale up or out**, and use **surge protection** to keep refreshes from crowding out report users.

## Capacity, bursting and smoothing

Everything in Fabric runs on a **capacity**: a pool of compute measured in **capacity units (CUs)**. Reports, refreshes, notebooks, pipelines and warehouse queries all draw from the same pool.

Real workloads are spiky. A refresh might need far more compute than the capacity provides for a few minutes, then nothing for an hour. Fabric handles this with two ideas.

**Bursting** lets an operation temporarily use more compute than your capacity size provides, so it finishes quickly instead of queuing.

**Smoothing** then spreads the cost of that operation over time. Microsoft's documentation says **interactive operations** are smoothed over a minimum of five minutes and up to 64 minutes, and **background operations** are smoothed over **24 hours**. In effect, a big refresh now is paid for out of the capacity you will have over the next day.

This is what makes a modest capacity feel larger than it is. The catch is that smoothed usage is borrowed from the future. If you keep borrowing faster than you pay back, the debt grows.

## Interactive and background work

Fabric treats two kinds of work differently, and the difference matters when throttling starts.

1. **Interactive** operations are things a person is waiting for. Microsoft gives **DAX queries from a Power BI report** as an example: every time someone opens or filters a report.
2. **Background** operations run without anyone watching. Microsoft gives **semantic model refreshes** as an example, and classes almost all warehouse operations as background.

Because background work is smoothed over a full day, a few heavy scheduled jobs can quietly use up much of tomorrow's capacity. The people who notice are often report users, not the person who scheduled the jobs.

## The four stages of throttling

Fabric measures how much **future capacity** your current usage has already consumed, and applies throttling in stages. These are the thresholds from Microsoft's throttling policy.

[[fig:fabric-throttle-stages]]

1. **Overage protection (up to 10 minutes).** Jobs can use up to 10 minutes of future capacity without any throttling. Most short spikes stay here.
2. **Interactive delay (10 to 60 minutes).** Fabric delays new interactive requests by **20 seconds** when they are submitted. Reports still work, but they feel slow.
3. **Interactive rejection (60 minutes to 24 hours).** Fabric **rejects** new interactive requests, so reports fail to load. Background operations can still start and run.
4. **Background rejection (over 24 hours).** Fabric rejects **all** requests, including refreshes and other scheduled jobs.

Two details are worth knowing. First, throttling only affects operations **requested after** it starts; jobs already running are allowed to finish. Second, usage above the protected 10 minutes becomes **carryforward**, and throttling continues until unused capacity **burns down** that carryforward. Quiet periods, such as overnight, are when a capacity recovers.

## How to see what is happening

Microsoft provides the **Microsoft Fabric Capacity Metrics app** for monitoring capacities. Its **Compute** page gives a 14-day view of usage, and Microsoft says data appears within about 10 to 15 minutes of the activity.

On the Compute page, the charts to look at are:

- **Utilisation**, to see how often you run above 100% and rely on smoothing
- **Throttling**, which shows how close you are to each throttling stage and includes **minutes to burndown**
- **Overages**, which shows carryforward building up and being paid back

The app also lets you drill into a single timepoint to see **which items and operations** used the capacity. That is usually where the answer is: one oversized semantic model, one notebook running too often, or several refreshes scheduled for the same hour.

The app itself doesn't send alerts, so Microsoft points to capacity notifications for that. [Microsoft's guide to throttling](https://learn.microsoft.com/en-us/fabric/enterprise/throttling) shows the relevant screens.

## What to do about it

Microsoft's guidance on optimising capacity describes three main strategies, plus a safety net.

[[fig:fabric-throttle-fixes]]

1. **Optimise first.** Microsoft says content creators should always optimise the design of their Fabric items. Trim unused columns from semantic models, refresh only what has changed, and reschedule overlapping jobs so they don't all land at once.
2. **Scale up.** If usage has genuinely grown, move to a larger SKU. F SKUs can be resized when you need to.
3. **Scale out.** Move some workspaces to a separate capacity, so one department's heavy workload doesn't throttle everyone else.
4. **Turn on surge protection.** This lets a capacity admin limit how much compute **background** operations can use, so report users keep working. It can be set for the whole capacity or per workspace. Microsoft is clear that it **isn't a substitute** for optimising or scaling.

There is also an emergency option for F SKUs: **pausing and resuming** the capacity. Microsoft says this stops throttling and returns the capacity to a healthy state immediately. But the remaining smoothed and carried-forward usage is **added to your Azure bill** when you pause, Microsoft notes overage billing costs three times the normal capacity rate, and content on the capacity is unavailable while it is paused. Use it rarely, and never as the plan.

## Plan for it from the start

Throttling is far easier to prevent than to firefight. When we help businesses set up Fabric, we suggest a few habits.

1. **Give the capacity an owner** who checks the Capacity Metrics app weekly, not only when users complain.
2. **Stagger scheduled refreshes and pipelines** rather than running everything at 7am.
3. **Separate development from production** so experiments in a notebook don't slow down the board's reports.
4. **Review new items before they go live**, especially large semantic models and frequently scheduled jobs.

## The bottom line

Throttling is not a fault. It is Fabric enforcing a budget: you can borrow compute from the future, but only so much. When reports slow down by 20 seconds or start failing, the capacity has borrowed more than it can repay quickly.

The fix starts with visibility. Install the **Capacity Metrics app**, find the items driving the usage, and **optimise them before buying more capacity**. Then decide whether you need to scale up, scale out or protect report users with surge protection.
