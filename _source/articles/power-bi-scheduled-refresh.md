---
slug: insights-power-bi-scheduled-refresh
title: Scheduled refresh in Power BI: keep your reports up to date
dek: How scheduled refresh works, when you need an on-premises data gateway, the daily limits to plan around, and how to stop refreshes failing quietly.
category: Power BI
author: thomas-forrester
audience: consulting
date: 2026-12-07
---

A Power BI report is only as useful as its latest numbers. If someone has to open Power BI Desktop every morning and press refresh, the report still depends on one person remembering to do it. **Scheduled refresh** removes that step: the Power BI service reloads the data on a timetable you set, so the figures are ready when your team arrives.

Setting it up takes minutes. Keeping it reliable takes a little planning: where your data lives, how often it really needs to update, and who hears about it when a refresh fails. This guide covers all three.

## In short

- Reports built in **Import mode** hold a copy of the data, so they need a **refresh** to show new numbers.
- Sources that Power BI can reach directly in the cloud refresh on their own. Sources inside your own network need an **on-premises data gateway**.
- Microsoft allows **up to 8 scheduled refreshes a day with Power BI Pro**, and **up to 48** on Premium, Premium Per User or Fabric capacity.
- Power BI **pauses** a schedule after **four failures in a row**, or after **two months** in which nobody opens the reports. Someone should own the schedule.

## Which reports need a refresh

Most small and mid-sized businesses build their reports in **Import mode**. Power BI copies the data into the semantic model, which is why reports feel fast. The downside is that the copy does not change until it is refreshed. Microsoft's documentation is clear that **only Import mode semantic models need a source data refresh**.

Models that use **DirectQuery** or a **live connection** work differently. They send queries to the source whenever someone uses the report, so there is no data copy to reload. Power BI still refreshes dashboard tiles roughly every hour, but you don't schedule a data refresh for them.

One more case: if your model was built from a Power BI Desktop file saved on **OneDrive or SharePoint Online**, Power BI checks about every hour whether the file has changed and syncs it. That is separate from the data refresh this article covers.

## Do you need a gateway?

This is the question that decides how much set-up is involved. The Power BI service runs in Microsoft's cloud. If it can reach your data source over a direct network connection, as with **Azure SQL Database**, no gateway is needed. You only enter the credentials.

If the data sits **inside your own network**, such as a SQL Server database on an office server, the cloud service can't reach it. Microsoft's answer is the **on-premises data gateway**: a small piece of software you install on a machine inside your network. It acts as a bridge between your data and the Power BI service.

[[fig:pbi-refresh-gateway]]

A detail that usually reassures IT teams: Microsoft states the gateway **needs no inbound ports** opened in your firewall. It makes **outbound** connections to the Azure service it connects to.

Watch out for mixed sources. If one query combines a cloud source with an on-premises one, the whole refresh goes through the gateway.

## Standard mode or personal mode

The gateway comes in two modes, and the choice matters for a business:

- **Standard mode** can be shared by several people, serves several data sources, and runs as a Windows service. It needs a local administrator to install it.
- **Personal mode** works only with Power BI, serves **one user** and **can't be shared**. It supports Import models only, not DirectQuery or live connections, and it runs as an interactive application, not a Windows service.

For anything your business depends on, we recommend **standard mode**. Microsoft itself recommends the standard gateway when several people manage data sources and credentials. A personal gateway on one analyst's laptop works until that laptop is closed, asleep or the person leaves. A gateway can only refresh when the machine it is installed on is switched on and running.

## How to set up a refresh schedule

Once the gateway question is settled, setting the schedule is quick. In the Power BI service:

1. Open the **workspace** and find the semantic model behind your report.
2. Open the model's **settings** and go to the **Refresh** section.
3. Check **Gateway and cloud connections**. If a gateway is needed, map each data source to a connection on that gateway.
4. Under **Data source credentials**, enter or update the sign-in details for each source.
5. Turn on **Configure a refresh schedule**, then choose the frequency, the time zone and the time slots.
6. Select **Apply**, then use **Refresh history** after the first run to confirm it succeeded.

Microsoft's [scheduled refresh guide](https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-scheduled-refresh) shows each of these screens if you want to follow along.

Two timing details are worth knowing. Power BI aims to start a refresh within **15 minutes** of the slot you chose, but it can be delayed by **up to an hour** when the service is busy, and it can start as early as **five minutes before**. So don't schedule a refresh at 8:55 for a meeting at 9:00.

## The limits to plan around

The limits depend on how your organisation is licensed. They are the main reason a refresh plan needs a little thought.

[[fig:pbi-refresh-limits]]

A few points behind the table:

- The daily allowance resets each day just after midnight, local time.
- On shared capacity (Pro), the daily limit also counts refreshes triggered through the REST API. Pressing **Refresh now** in the service is not counted against the eight scheduled refreshes.
- A refresh on shared capacity must finish in **under two hours**. On Premium the maximum is **five hours**.

Most businesses need far fewer refreshes than they think. Ask how often the source data actually changes and how often people act on it. A sales report checked each morning needs one refresh before the working day, not eight spread across it. Each refresh also puts load on your source systems and gateway.

## Stop refreshes failing quietly

The bigger risk is not a refresh that fails once. It is a refresh that **stopped** weeks ago without anyone noticing. Microsoft documents two ways this happens:

1. **Four consecutive failures.** Power BI deactivates the schedule after four failed refreshes in a row, or when it detects an error it can't recover from. The threshold can't be changed.
2. **Two months of inactivity.** If nobody visits any dashboard or report built on the model for two months, scheduled refresh is paused and the model owner is emailed.

The usual causes of failure are expired passwords, a gateway machine that was switched off or restarted, or a source that moved. To catch them early:

- Give every important semantic model a **named owner** who receives the failure emails, and make sure that is a monitored mailbox.
- Check **Refresh history** on the model after any change. It shows each refresh's status, start time, duration and any error message.
- Put the gateway on an **always-on machine**, not a laptop, and add a second person who can manage it.
- Show a **"data last refreshed" date** on the report itself, so readers notice when the numbers are stale.

## The bottom line

Scheduled refresh is what turns a Power BI report from a file someone updates into a service the business can rely on. Decide whether you need a gateway, use **standard mode** if you do, set a schedule that matches how often the data really changes, and make sure a named person hears about failures. Ten minutes of planning now avoids a board meeting run on last month's numbers.
