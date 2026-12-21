---
slug: insights-power-bi-share-reports
title: How to share Power BI reports safely: links, apps or workspaces
dek: Four ways to get a Power BI report to the right people, which licence each reader needs, and the default settings to check before you press Share.
category: Power BI
author: efua-angela
audience: consulting
date: 2026-12-21
---

Your Power BI report is finished and people want to see it. The quickest answer is to press **Share** and send a link. That works for one report and two colleagues. It becomes hard to manage once you have ten reports, forty readers and an outside accountant who needs just one of them.

Power BI has several ways to share, and each one gives people a different level of access. This guide explains which to use, who needs a licence, and the settings that can expose more data than you intended.

## In short

- Use a **workspace app** for most readers, a **sharing link** for one report and a few people, and **workspace access** for the team that builds reports.
- Readers normally need a **Power BI Pro** or **Premium Per User** licence, unless the content sits on a large enough capacity.
- **Turn off resharing** if you want to stay in control of who sees a report. It is on by default.
- Never use **Publish to web** for business data. Anyone on the internet can open it.

## Four routes at a glance

[[fig:pbi-share-routes]]

The rest of this guide takes each route in turn, then covers licences and guests.

## Route 1: a sharing link for one report

A sharing link suits a small audience who need a single report. In the Power BI service:

1. Open the report and select **Share**.
2. In the **Send link** dialog, choose who the link works for.
3. Check the permissions, then copy the link or send it by email, Outlook, PowerPoint or Teams.

Step 2 matters most. There are three choices:

- **People in your organization** works for any colleague who has the link. It doesn't work for external or guest users.
- **Specific people** works only for the people or groups you name. It can include guests already set up in your organisation's Microsoft Entra ID.
- **People with existing access** gives nobody new access. It is simply a web address for people who can already open the report.

For anything sensitive, such as payroll or margin, choose **Specific people**.

**Check the resharing setting too.** Links to a report include permission to reshare by default, so your readers can pass it on. Microsoft's planning guidance suggests clearing **Allow recipients to share this report** when you want to keep control.

## Route 2: a workspace app for most readers

Microsoft's guidance is that a Power BI app is generally the best practice for **most report readers**. An app packages the reports from one workspace into a single, tidy place to visit. The documentation now calls this a **workspace app**.

[[fig:pbi-share-app]]

Apps solve three common problems:

- **One place to look.** Readers open one app instead of hunting through old emails for links.
- **Different content for different groups.** You can create up to **25 audiences** in an app and choose what each one sees. Sales sees the sales pages, and finance sees the finance reports.
- **Changes stay private until you're ready.** The workspace is your staging area. Edits to a report don't reach readers until you select **Update app**.

To publish one, open the workspace and select **Create app**. You then work through three tabs, **Setup**, **Content** and **Audience**, before selecting **Publish app**.

Add **security groups** to each audience instead of individual names where you can. Adding or removing a named person means republishing the app, while a group can be updated without touching it.

Each workspace can have only **one** workspace app. Microsoft also offers a newer item called an **org app**, which allows several per workspace. The two can sit side by side, but they behave differently: changes saved to an org app are visible to readers straight away. Microsoft's [org apps guide](https://learn.microsoft.com/en-us/power-bi/explore-reports/org-app-items) compares them.

## Route 3: workspace access for the people who build

Giving someone a workspace role lets them into the **whole workspace**, not one report. Even the most limited role, **Viewer**, can view every item stored there.

That is right for the people who build and maintain reports. Microsoft says it can also make sense for small, informal teams who work closely together. For everyone else it usually shows too much, including drafts.

## Route 4: Publish to web, for public data only

**Publish to web** creates a public page. Microsoft's warning is direct: **anyone on the internet can view the report**, and no sign-in is needed.

It suits open data, such as published statistics on a charity's website. It is the wrong choice for sales, customer, staff or financial data, even if you only send the address to one person.

If you think someone may have used it already, check now:

1. Open the workspace and select the **Settings** gear.
2. Select **Manage embed codes** to see which of its reports have been made public.
3. Delete any that shouldn't be there. This disables the public links to that report.

A Power BI administrator can also restrict the feature to specific security groups, or turn it off, in the admin portal's tenant settings.

## Who needs a licence?

This catches many smaller businesses out. In a standard Pro workspace, **the person sharing and the people reading** both need a paid licence.

[[fig:pbi-share-licences]]

The exception is content held on a **Premium capacity or a Fabric capacity of F64 or larger**. There, readers can use a free licence. Smaller Fabric capacities don't include this, so readers still need Pro.

Work out the number of readers before you choose a route. A handful of readers points to Pro licences. A large audience makes the capacity option worth comparing.

## Sharing with your accountant or a client

People outside your organisation can be invited as **guests** through Microsoft Entra ID. You can share a report with a guest or add them to an app.

Guests still need the right licence: a Pro or Premium Per User licence, either their own or one you assign, or content held on Premium capacity. Test with one guest before you promise access to a whole client team.

## Hiding a page doesn't protect the data

It's tempting to hide a page or a visual and share the rest. Microsoft states plainly that **hiding isn't a security measure**. By default, a reader's access isn't limited to the data visible on the report page.

If people should see only some of the data, control it in the semantic model:

- **Row-level security** limits which rows each person sees, such as their own region.
- **Object-level security** limits which tables and columns they see, such as a salary column.

Remember that row-level security doesn't restrict people who can edit the semantic model. That is another reason to keep readers out of the Contributor, Member and Admin roles.

## A five-minute access check

Pick your most sensitive report and run through this list:

1. Select **Share**, then **More options (...)**, then **Manage permissions**.
2. Look at the existing links. Remove any **People in your organization** links you didn't intend.
3. Look at direct access. Remove anyone who has left or changed role.
4. When you remove someone, choose to remove their access to **related content** too, as Microsoft recommends.
5. Check who holds a role in the workspace, because that gives access to the report as well.

Microsoft's [sharing guide](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-share-dashboards) shows these screens.

## The bottom line

Match the route to the audience. Use a **workspace app** for most readers, a **Specific people** link for one-off sharing, and **workspace roles** for the people who build. Keep **Publish to web** for data you'd be happy to see on a public website.

Then check licences before you launch, turn off resharing where it matters, and protect sensitive data in the semantic model rather than by hiding pages.
