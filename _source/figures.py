"""Branded, responsive HTML/CSS figures embedded in Insights articles via [[fig:name]]."""


def step(title, sub="", cls=""):
    return f'<div class="fstep {cls}"><strong>{title}</strong>{f"<small>{sub}</small>" if sub else ""}</div>'


def flow(*steps):
    return '<div class="flow">' + "".join(steps) + "</div>"


def table(caption, head, rows, hl=()):
    th = "".join(f"<th>{h}</th>" for h in head)
    hl_attr = ' class="hl"'
    trs = "".join(
        "<tr" + (hl_attr if i in hl else "") + ">" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
        for i, r in enumerate(rows)
    )
    return f'<div class="mini-table"><p>{caption}</p><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


FIGURES = {
    # ---------------------------------------------------------------- automation
    "manual-vs-automated": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label fig-label--bad"><span>Manual</span><em>Every week, by hand</em></div>
    {flow(step("Export", "from each system", "bad"), step("Copy &amp; paste", "into the template", "bad"), step("Fix formulas", "that broke", "bad"), step("Check totals", "line by line", "bad"), step("Email it", "and hope it's right", "bad"))}
  </div>
  <div class="fig-row">
    <div class="fig-label fig-label--good"><span>Automated</span><em>Set up once</em></div>
    {flow(step("Connect", "to the sources", "good"), step("Power Query", "cleans the data", "good"), step("Data model", "one KPI definition", "good"), step("Scheduled refresh", "runs overnight", "good"), step("Report ready", "when people arrive", "good gold"))}
  </div>
  <figcaption>The same report, two ways. Automation captures the manual steps once and repeats them reliably on a schedule.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric
    "fabric-architecture": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Your data sources</p>{step("CRM")}{step("Finance system")}{step("Excel &amp; SharePoint")}{step("Cloud apps")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">Microsoft Fabric</p>
      {step("Data Factory", "pipelines &amp; Dataflows Gen2", "dark")}
      <div class="arch-lake"><p>OneLake <small>one copy of your data</small></p><div class="arch-pair">{step("Lakehouse", "", "dark")}{step("Warehouse", "", "dark")}</div></div>
      {step("Semantic model", "one definition of every KPI", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">Everyone sees</p>{step("Power BI reports", "", "gold")}{step("Dashboards", "", "gold")}{step("Excel analysis", "", "gold")}</div>
  </div>
  <figcaption>How the pieces fit: data is loaded once into OneLake, modelled once, and reused by every report.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- career
    "career-journey": '''
<figure class="fig">
  <ol class="journey">
    <li><span class="j-dot"></span><div><em>Nigeria</em><strong>Asset Production Engineer, NNPC</strong><small>Oil production facilities</small></div></li>
    <li><span class="j-dot"></span><div><em>The move</em><strong>Relocated to the UK</strong><small>To join my wife</small></div></li>
    <li><span class="j-dot j-dot--muted"></span><div><em>Survival jobs</em><strong>Fish factory, then solar panels</strong><small>One week, then five months</small></div></li>
    <li><span class="j-dot j-dot--blue"></span><div><em>Evenings</em><strong>Self-taught Excel, SQL &amp; Power BI</strong><small>Focused on what UK employers asked for</small></div></li>
    <li><span class="j-dot j-dot--gold"></span><div><em>Within six months</em><strong>UK Data Analyst</strong><small>First role in data</small></div></li>
    <li><span class="j-dot j-dot--gold"></span><div><em>Today</em><strong>Senior Data Analyst &amp; founder</strong><small>Intelligence With Data</small></div></li>
  </ol>
  <figcaption>The journey at a glance.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql joins
    "sql-joins": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("customers", ["customer_id", "name"], [["1", "Ada"], ["2", "Ben"], ["3", "Cy"]])}
    {table("orders", ["order_id", "customer_id", "amount"], [["10", "1", "120"], ["11", "1", "900"], ["13", "2", "600"]])}
  </div>
  <div class="tbl-grid">
    {table("INNER JOIN &rarr; matches only", ["name", "order_id"], [["Ada", "10"], ["Ada", "11"], ["Ben", "13"]])}
    {table("LEFT JOIN &rarr; every customer", ["name", "order_id"], [["Ada", "10"], ["Ada", "11"], ["Ben", "13"], ["Cy", '<span class="null">NULL</span>']], hl=(3,))}
  </div>
  <figcaption>Cy has never ordered. An INNER JOIN drops her; a LEFT JOIN keeps her with a NULL, which is exactly how you find customers who haven't bought.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- window
    "sql-window": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC)", ["customer_id", "order_id", "order_date", "order_rank"],
           [["1", "11", "2026-02-10", "<b>1</b>"], ["1", "10", "2026-01-05", "2"], ["2", "13", "2026-03-20", "<b>1</b>"], ["2", "12", "2026-03-01", "2"]], hl=(0, 2))}
  </div>
  <figcaption>Numbering restarts for each customer. Keep <code>order_rank = 1</code> and you have each customer's latest order.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- medallion
    "medallion-flow": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Sources</p>{step("Online shop", "JSON orders")}{step("Stock system", "CSV files")}{step("CRM", "customer export")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">OneLake, one layer per lakehouse</p>
      {step("Bronze", "raw: stored exactly as it arrived", "dark")}
      {step("Silver", "cleaned: fixed, standardised, de-duplicated", "dark")}
      {step("Gold", "curated: shaped for reports", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">People use</p>{step("Power BI reports", "", "gold")}{step("SQL queries", "", "gold")}{step("Excel analysis", "", "gold")}</div>
  </div>
  <figcaption>Data flows one way: it lands untouched in bronze, is cleaned in silver, and is shaped for reporting in gold. Reports read from gold only.</figcaption>
</figure>''',

    "medallion-data": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("Bronze: as it arrived", ["order_id", "order_date", "amount"], [["101", "03/11/2026", "120"], ["101", "03/11/2026", "120"], ["102", "2026-11-03", "80"], ["TEST1", "2026-11-03", "1"]], hl=(1, 3))}
    {table("Silver: cleaned", ["order_id", "order_date", "amount"], [["101", "2026-11-03", "120"], ["102", "2026-11-03", "80"]])}
  </div>
  <div class="tbl-grid tbl-grid--one">
    {table("Gold: ready for the report", ["order_date", "orders", "sales"], [["2026-11-03", "2", "200"]], hl=(0,))}
  </div>
  <figcaption>The same orders at each layer. Silver removes the duplicate and the test order and fixes the date format; gold summarises the clean rows into daily sales.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql order of execution
    "sql-logical-order": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("As you write it", ["#", "clause"], [["1", "SELECT"], ["2", "FROM"], ["3", "WHERE"], ["4", "GROUP BY"], ["5", "HAVING"], ["6", "ORDER BY"]], hl=(0,))}
    {table("As SQL processes it", ["#", "clause", "what happens"], [["1", "FROM &amp; JOIN", "find the rows"], ["2", "WHERE", "filter rows"], ["3", "GROUP BY", "make groups"], ["4", "HAVING", "filter groups"], ["5", "SELECT", "calculate columns, name aliases"], ["6", "DISTINCT", "remove duplicates"], ["7", "ORDER BY", "sort"], ["8", "TOP / LIMIT", "keep the first rows"]], hl=(4,))}
  </div>
  <figcaption>You write SELECT first, but SQL works it out almost last. Anything named in SELECT, such as an alias, doesn't exist yet for WHERE, GROUP BY or HAVING. It does exist for ORDER BY.</figcaption>
</figure>''',

    "sql-where-having": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("1. WHERE status = 'Complete'", ["order_id", "region", "value", "status"], [["2", "North", "400", "Complete"], ["3", "South", "100", "Cancelled"], ["4", "South", "300", "Complete"], ["6", "East", "25", "Complete"]], hl=(1,))}
    {table("2. GROUP BY region", ["region", "sales"], [["North", "800"], ["South", "660"], ["East", "75"]])}
  </div>
  <div class="tbl-grid tbl-grid--one">
    {table("3. HAVING SUM(...) &gt; 200", ["region", "sales"], [["North", "800"], ["South", "660"]], hl=(0, 1))}
  </div>
  <figcaption>WHERE removes individual rows before grouping (the cancelled order goes). GROUP BY then totals what is left, and HAVING removes whole groups afterwards (East, at 75, goes). Only some of the orders are shown in step 1.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- power bi shared semantic model
    "pbi-shared-model": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label fig-label--bad"><span>Copied</span><em>One model per report</em></div>
    {flow(step("Sales report", "own copy of the data", "bad"), step("Finance report", "own copy, own measures", "bad"), step("Board pack", "another copy", "bad"), step("Three refreshes", "three versions of revenue", "bad"))}
  </div>
  <div class="fig-row">
    <div class="fig-label fig-label--good"><span>Shared</span><em>One model, many reports</em></div>
    {flow(step("One semantic model", "refreshed once", "good"), step("Live connection", "reports point at it", "good"), step("Sales, finance, board", "thin reports, no data", "good"), step("One revenue figure", "everywhere", "good gold"))}
  </div>
  <figcaption>The same three reports, two ways. When each report carries its own copy of the data, definitions drift apart. When every report connects to one shared semantic model, a measure is defined and refreshed in one place.</figcaption>
</figure>''',

    "pbi-shared-model-roles": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Who needs what", ["person", "works on", "needs"], [["Model owner", "the semantic model: data, relationships, measures", "Admin, Member or Contributor role on the model workspace"], ["Report author", "thin reports connected to the model", "Build permission on the model"], ["Report reader", "viewing reports", "access to the report or app, not Build"]], hl=(1,))}
  </div>
  <figcaption>Three jobs, three levels of access. The key one is Build permission: it lets a report author create new reports from the shared model without being able to change the model itself.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric onelake shortcuts
    "onelake-shortcut": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Data stays where it lives</p>{step("Sales lakehouse", "another Fabric workspace")}{step("Azure Data Lake", "ADLS Gen2")}{step("Amazon S3", "another cloud")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">Your lakehouse in OneLake</p>
      {step("Tables / sales_orders", "shortcut, read as a table", "dark")}
      {step("Tables / budgets", "shortcut, read as a table", "dark")}
      {step("Files / supplier_feeds", "shortcut to raw files", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">People use</p>{step("SQL analytics endpoint", "", "gold")}{step("Power BI semantic model", "", "gold")}{step("Notebooks", "", "gold")}</div>
  </div>
  <figcaption>Shortcuts are pointers, not copies. The data stays in its original location, but it appears as folders in your lakehouse, so SQL, Power BI and notebooks can read it in one place.</figcaption>
</figure>''',

    "shortcut-or-copy": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Shortcut or copy?", ["situation", "use", "why"], [["Clean Delta table owned by another team", "Shortcut", "one source of truth, nothing to sync"], ["Raw files in another cloud, needed as-is", "Shortcut", "no new pipeline to build"], ["Messy data that needs cleaning first", "Copy &amp; transform", "fix it once, then report from the result"], ["Month-end figures that must not change", "Copy", "a snapshot stays fixed when the source changes"]], hl=(0, 1))}
  </div>
  <figcaption>A simple rule of thumb: if the data is already fit for use, point to it with a shortcut. If it needs work or must be frozen at a point in time, copy it.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql lapsed customers
    "sql-lapsed-bands": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label"><span>Last order</span><em>Checked on 1 Dec 2026</em></div>
    {flow(step("Active", "in the last 3 months", "good"), step("At risk", "3 to 6 months ago", "gold"), step("Lapsed", "more than 6 months ago", "bad"), step("Never ordered", "no completed orders", "bad"))}
  </div>
  <figcaption>Every customer lands in exactly one group, based only on the date of their most recent completed order. The cut-off dates move forward each time you run the check.</figcaption>
</figure>''',

    "sql-lapsed-shape": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("orders: one row per order", ["customer", "order_date", "status"], [["Ada", "2026-09-02", "Complete"], ["Ada", "2026-10-20", "Complete"], ["Ben", "2026-06-18", "Complete"], ["Eve", "2026-04-02", "Complete"], ["Eve", "2026-10-05", "Cancelled"]], hl=(4,))}
    {table("result: one row per customer", ["customer", "last_order_date", "customer_status"], [["Ada", "2026-10-20", "Active"], ["Ben", "2026-06-18", "At risk"], ["Eve", "2026-04-02", "Lapsed"], ["Dee", '<span class="null">NULL</span>', "Never ordered"]], hl=(2, 3))}
  </div>
  <figcaption>The query turns many order rows into one row per customer. Eve's cancelled October order is ignored, so she shows as lapsed. Dee is on the customer list but has no orders, so the LEFT JOIN keeps her with a NULL date.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- power bi calculate
    "pbi-calculate-steps": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label"><span>North Sales</span><em>on the South row</em></div>
    {flow(step("1. Start", "Region = South, Year = 2026"), step("2. Apply filter", "Region = North replaces South", "gold"), step("3. New context", "Region = North, Year = 2026", "good"), step("4. Evaluate", "[Total Sales] for North in 2026", "good"))}
  </div>
  <figcaption>What CALCULATE does in one cell. The South row arrives with two filters. The new Region filter replaces the old one because it is on the same column, while the Year filter is left alone. Only then is the sum worked out.</figcaption>
</figure>''',

    "pbi-calculate-results": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("The same table visual with four measures", ["Region", "Total Sales", "North Sales", "North Sales (kept)", "% of all regions"], [["North", "500", "500", "500", "50%"], ["South", "300", "500", '<span class="null">blank</span>', "30%"], ["East", "200", "500", '<span class="null">blank</span>', "20%"], ["Total", "1,000", "500", "500", "100%"]], hl=(1,))}
  </div>
  <figcaption>Sample figures. North Sales replaces each row's region filter, so every row shows North. The KEEPFILTERS version keeps both filters, so South and East return blank. The percentage removes the region filter from the bottom of the division, so every row is compared with all regions.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric deployment pipelines
    "fabric-deploy-stages": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Development stage</p>{step("Dev workspace", "where you build and edit")}{step("Semantic model", "points to test data")}{step("Report", "")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">Test stage</p>{step("Test workspace", "a small group checks it", "gold")}{step("Semantic model", "rule: test data source", "gold")}{step("Report", "", "gold")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric"><p class="arch-h arch-h--light">Production stage</p>{step("Prod workspace", "what the business uses", "dark")}{step("Semantic model", "rule: live data source", "dark")}{step("Report", "", "dark")}</div>
  </div>
  <figcaption>A deployment pipeline links one workspace to each stage. You build in development, deploy to test for checking, then deploy to production. Deployment rules in the test and production stages swap in the right data source for each stage.</figcaption>
</figure>''',

    "fabric-deploy-copied": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("What a deployment does with a semantic model", ["part", "deployed?", "what to do"], [["Model definition (tables, measures, relationships)", "Yes", "nothing, it is copied over"], ["The data itself", "No", "refresh the model in the target stage"], ["Data source credentials", "No", "set them once in the target stage"], ["Refresh schedule", "No", "set it once in the target stage"], ["Workspace roles and permissions", "No", "manage access per workspace"]], hl=(1, 2, 3))}
  </div>
  <figcaption>Deploying copies the design of a semantic model, not its data or its settings. The first time you deploy to a new stage, plan to add credentials, a refresh schedule and a refresh there.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql ranking functions
    "sql-ranking-ties": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("North region, ranked by sales (highest first)", ["sales", "row_num", "rank_num", "dense_num"], [["9,000", "1", "1", "1"], ["7,500", "2", "<b>2</b>", "<b>2</b>"], ["7,500", "3", "<b>2</b>", "<b>2</b>"], ["6,000", "4", "<b>4</b>", "<b>3</b>"]], hl=(1, 2, 3))}
  </div>
  <figcaption>The result of the query above for Amira, Ben, Chloe and Dev. Ben and Chloe tie on 7,500. ROW_NUMBER (row_num) still gives them different numbers. RANK (rank_num) gives them both 2 and then skips to 4 for Dev. DENSE_RANK (dense_num) gives them both 2 and carries on with 3.</figcaption>
</figure>''',

    "sql-ranking-top-n": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("RANK() per region: keep rank_num &lt;= 2", ["region", "salesperson", "sales", "rank_num"], [["North", "Amira", "9,000", "1"], ["North", "Ben", "7,500", "2"], ["North", "Chloe", "7,500", "2"], ["North", "Dev", "6,000", "4"], ["South", "Ella", "8,000", "1"], ["South", "Femi", "8,000", "1"], ["South", "Grace", "5,000", "3"], ["South", "Hari", "4,000", "4"]], hl=(0, 1, 2, 4, 5))}
    {table("ROW_NUMBER() per region, name as tie-breaker: keep row_num &lt;= 2", ["region", "salesperson", "sales", "row_num"], [["North", "Amira", "9,000", "1"], ["North", "Ben", "7,500", "2"], ["North", "Chloe", "7,500", "3"], ["North", "Dev", "6,000", "4"], ["South", "Ella", "8,000", "1"], ["South", "Femi", "8,000", "2"], ["South", "Grace", "5,000", "3"], ["South", "Hari", "4,000", "4"]], hl=(0, 1, 4, 5))}
  </div>
  <figcaption>The same top-two filter with two different functions. Highlighted rows are kept. With RANK, North keeps three people because Ben and Chloe share second place. With ROW_NUMBER, every region keeps exactly two, and Chloe is left out only because of the tie-breaker.</figcaption>
</figure>''',

    "sql-ranking-choose": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Which ranking function answers which question", ["the question", "use", "a tie gives"], [["Exactly N rows, no more", "ROW_NUMBER", "1, 2, 3, 4"], ["Tied rows share a place", "RANK", "1, 2, 2, 4"], ["Everyone with the top N values", "DENSE_RANK", "1, 2, 2, 3"]])}
  </div>
  <figcaption>Pick the function from the question you are answering. The last column shows how each one numbers four rows when the second and third rows tie. With ROW_NUMBER, add a tie-breaker so the tied rows are numbered the same way every time.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- power bi scheduled refresh
    "pbi-refresh-gateway": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Inside your network</p>{step("SQL Server", "on an office server")}{step("Other on-premises sources", "")}{step("Gateway machine", "always on, standard mode", "gold")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">Power BI service</p>
      {step("Refresh schedule", "e.g. 6:00 every weekday", "dark")}
      {step("Semantic model", "Import mode copy reloaded", "dark")}
      {step("Cloud sources", "e.g. Azure SQL, no gateway needed", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">Your team sees</p>{step("Reports", "today's numbers", "good")}{step("Dashboards", "", "good")}</div>
  </div>
  <figcaption>On schedule, the Power BI service reloads the semantic model. Cloud sources it can reach directly need no gateway. Sources inside your network are reached through the on-premises data gateway, which only makes outbound connections, so no inbound firewall ports are opened.</figcaption>
</figure>''',

    "pbi-refresh-limits": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Scheduled refresh limits from Microsoft's documentation", ["", "Power BI Pro (shared capacity)", "Premium, Premium Per User or Fabric capacity"], [["Scheduled refreshes per day", "up to 8", "up to 48"], ["Longest a refresh can run", "under 2 hours", "5 hours on Premium"], ["Schedule stops after", "4 failures in a row, or 2 months with no report visits", "4 failures in a row, or 2 months with no report visits"]], hl=(2,))}
  </div>
  <figcaption>The first two rows depend on your licence. The last row applies to everyone: a schedule can stop on its own, which is why every important model needs an owner who reads the failure emails.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric mirroring
    "fabric-mirroring-flow": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Your operational database</p>{step("SQL Server", "on an office server")}{step("Changes", "new and updated rows")}{step("Gateway", "only if behind a firewall", "gold")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">Mirrored database in OneLake</p>
      {step("Replication", "continuous, near real time", "dark")}
      {step("Delta tables", "a read-only copy of the source tables", "dark")}
      {step("SQL analytics endpoint", "created for you", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">People use</p>{step("Power BI", "including Direct Lake", "good")}{step("T-SQL queries", "", "good")}{step("Notebooks", "", "good")}</div>
  </div>
  <figcaption>How mirroring works. Once it is set up, changes in the source database are copied into OneLake as Delta tables, without a pipeline or schedule to maintain. Reports, SQL queries and notebooks read the mirrored copy, not the live system.</figcaption>
</figure>''',

    "fabric-mirroring-cost": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("What mirroring uses, according to Microsoft's documentation", ["part", "uses your capacity?", "note"], [["Background replication into OneLake", "No", "free; it doesn't consume capacity"], ["Storage for mirrored data", "Free up to a limit", "1 TB per capacity unit, e.g. 64 TB on an F64"], ["Querying with SQL, Power BI or Spark", "Yes", "charged at regular rates"], ["Extended capabilities (change data feed, views)", "Yes, if turned on", "billed on usage"]], hl=(2,))}
  </div>
  <figcaption>Copying the data in is free, and so is storage up to a generous limit. What you pay for is using the data: every query and report refresh draws on your Fabric capacity as normal. The capacity must be running, because a paused capacity stops replication.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql abc analysis
    "sql-abc-steps": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label"><span>ABC analysis</span><em>One query, five steps</em></div>
    {flow(step("1. Total", "revenue per customer, last 12 months"), step("2. Rank", "highest revenue first"), step("3. Running total", "add each customer to those above"), step("4. Share", "running total &divide; grand total", "gold"), step("5. Group", "A to 80%, B to 95%, C the rest", "good"))}
  </div>
  <figcaption>How the query works, in order. Each customer's revenue is totalled, customers are ranked, a running total is built, it is turned into a share of all revenue, and that share decides the group.</figcaption>
</figure>''',

    "sql-abc-ties": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("Default frame: ORDER BY revenue DESC", ["customer", "revenue", "running_revenue"], [["C03", "1,200", "7,200"], ["C04", "800", "<b>8,800</b>"], ["C05", "800", "<b>8,800</b>"], ["C06", "500", "9,300"]], hl=(1, 2))}
    {table("Fixed: tie-breaker and ROWS frame", ["customer", "revenue", "running_revenue"], [["C03", "1,200", "7,200"], ["C04", "800", "<b>8,000</b>"], ["C05", "800", "<b>8,800</b>"], ["C06", "500", "9,300"]], hl=(1,))}
  </div>
  <figcaption>C04 and C05 both spent 800. In the first table, the default RANGE frame adds tied rows together, so both show 8,800 and nobody shows 8,000. In the second, a tie-breaker and a ROWS frame add one customer at a time, so the running total climbs in single steps.</figcaption>
</figure>''',

    "sql-abc-result": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Result: ten customers, 10,000 of revenue", ["customer", "revenue", "cumulative %", "group"], [["C01", "3,500", "35.0", "A"], ["C02", "2,500", "60.0", "A"], ["C03", "1,200", "72.0", "A"], ["C04", "800", "80.0", "A"], ["C05", "800", "88.0", "B"], ["C06", "500", "93.0", "B"], ["C07", "300", "96.0", "B"], ["C08", "200", "98.0", "C"], ["C09", "150", "99.5", "C"], ["C10", "50", "100.0", "C"]], hl=(0, 1, 2, 3))}
  </div>
  <figcaption>Four customers (highlighted) bring in 80% of revenue and form group A. C07 takes the total past 95%, but it was at 93% before C07, so C07 is in group B. The last three customers share the final 4%.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- power query cleaning
    "pbi-pq-steps": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label fig-label--bad"><span>Messy export</span><em>As it arrives</em></div>
    {flow(step("Wrong types", "dates read as text", "bad"), step("Gaps", "value shown once", "bad"), step("Combined", "&ldquo;Leeds - North&rdquo;", "bad"), step("Month columns", "Jan, Feb, Mar&hellip;", "bad"), step("Duplicates", "rows repeated", "bad"))}
  </div>
  <div class="fig-row">
    <div class="fig-label fig-label--good"><span>Applied steps</span><em>Recorded once, run again</em></div>
    {flow(step("1. Data types", "UK locale for dates", "good"), step("2. Fill down", "fills null cells", "good"), step("3. Split column", "by delimiter", "good"), step("4. Unpivot", "other columns", "good"), step("5. Remove duplicates", "case-sensitive", "good gold"))}
  </div>
  <figcaption>Each problem in a typical export has a matching Power Query step. The steps are recorded in order in the Applied steps list, and the original file is never changed.</figcaption>
</figure>''',

    "pbi-pq-fill-down": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("Before: region shown once", ["region", "rep", "sales"], [["North", "Amir", "400"], ['<span class="null">null</span>', "Beth", "250"], ['<span class="null">null</span>', "Chen", "300"], ["South", "Dana", "500"], ['<span class="null">null</span>', "Ed", "150"]], hl=(1, 2, 4))}
    {table("After: Fill &gt; Down", ["region", "rep", "sales"], [["North", "Amir", "400"], ["<b>North</b>", "Beth", "250"], ["<b>North</b>", "Chen", "300"], ["South", "Dana", "500"], ["<b>South</b>", "Ed", "150"]], hl=(1, 2, 4))}
  </div>
  <figcaption>Fill down copies each region into the null cells below it until it reaches a new value. Now every row has a region, so totals by region are correct.</figcaption>
</figure>''',

    "pbi-pq-unpivot": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("Before: one column per month", ["product", "Jan", "Feb", "Mar"], [["Tea", "120", "90", "150"], ["Coffee", "200", "180", "210"]])}
    {table("After: Unpivot other columns", ["product", "month", "sales"], [["Tea", "Jan", "120"], ["Tea", "Feb", "90"], ["Tea", "Mar", "150"], ["Coffee", "Jan", "200"], ["Coffee", "Feb", "180"], ["Coffee", "Mar", "210"]])}
  </div>
  <figcaption>The same numbers in two shapes. Unpivoting turns the month headings into values in a Month column, giving one row per product per month. When April's column appears, Unpivot other columns adds it as new rows automatically.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric sql endpoint
    "fabric-endpoint-sync": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">You write data</p>{step("Notebook", "Spark saveAsTable")}{step("Load to tables", "CSV or Parquet")}{step("Pipeline or dataflow", "")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">Lakehouse in OneLake</p>
      {step("Tables area", "Delta tables: visible", "dark")}
      {step("Files area", "CSV, JSON, Parquet: never visible", "bad")}
      {step("Metadata sync", "reads each Delta log in the background", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">SQL analytics endpoint</p>{step("SQL tables", "read-only", "gold")}{step("T-SQL queries", "", "good")}{step("Power BI", "", "good")}</div>
  </div>
  <figcaption>How a table reaches the SQL analytics endpoint. Only Delta tables in the Tables area are picked up. Metadata sync reads their Delta logs and updates the endpoint's read-only SQL tables, which T-SQL queries and Power BI then use.</figcaption>
</figure>''',

    "fabric-endpoint-checklist": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Missing table or column: what to check", ["what you see", "likely cause", "fix"], [["Table missing", "Data is in Files", "Load to tables, or saveAsTable"], ["Table missing", "Not Delta format", "Rewrite with format(\"delta\")"], ["Table missing", "External Spark table", "Use a shortcut in Tables"], ["Old or missing rows", "Sync hasn't caught up", "Select Refresh"], ["Table missing", "Reserved schema name", "Rename the schema"], ["Column missing or cut short", "Type or Delta feature", "Check the limitations page"]], hl=(3,))}
  </div>
  <figcaption>The six common causes side by side. Most problems are the first or the fourth: the data is still a file, or the sync hasn't caught up yet, so start there.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql union vs union all
    "sql-union-vs-all": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("UNION ALL: 6 rows, total &pound;200", ["sale_date", "customer_email", "amount"], [["2026-12-01", "ada@example.com", "25.00"], ["2026-12-01", "ben@example.com", "40.00"], ["2026-12-02", "cara@example.com", "15.00"], ["2026-12-01", "ada@example.com", "25.00"], ["2026-12-02", "dev@example.com", "60.00"], ["2026-12-03", "ben@example.com", "35.00"]], hl=(0, 3))}
    {table("UNION: 5 rows, total &pound;175", ["sale_date", "customer_email", "amount"], [["2026-12-01", "ada@example.com", "25.00"], ["2026-12-01", "ben@example.com", "40.00"], ["2026-12-02", "cara@example.com", "15.00"], ["2026-12-02", "dev@example.com", "60.00"], ["2026-12-03", "ben@example.com", "35.00"]], hl=(0,))}
  </div>
  <figcaption>The same two tables stacked two ways. UNION ALL keeps both of Ada's &pound;25 sales (highlighted), one from the shop and one online. UNION sees two identical rows and keeps only one, so the total drops by &pound;25.</figcaption>
</figure>''',

    "sql-union-choose": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Which set operator do you need?", ["you want", "use", "duplicates"], [["Every row from both, to count or sum", "UNION ALL", "Kept"], ["One unique list from both", "UNION", "Removed"], ["Rows that are in both", "INTERSECT", "Removed"], ["Rows in the first but not the second", "EXCEPT", "Removed"]], hl=(0,))}
  </div>
  <figcaption>Pick the operator by the question you are asking. UNION ALL (highlighted) is the only one that keeps duplicate rows, so it is the safe choice for transactions you will add up.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- power bi sharing
    "pbi-share-routes": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Which route for which audience?", ["route", "best for", "what people can open"], [["Workspace app", "Most readers", "The reports you choose for their audience"], ["Sharing link", "A few people, one report", "That report"], ["Workspace access", "The team that builds reports", "Everything in the workspace"], ["Publish to web", "Public data only", "The report, open to anyone on the internet"]], hl=(0,))}
  </div>
  <figcaption>Four ways to share, side by side. A workspace app (highlighted) is the best starting point for most readers. Publish to web is different from the rest because it needs no sign-in at all.</figcaption>
</figure>''',

    "pbi-share-app": f'''
<figure class="fig">
  <div class="arch">
    <div class="arch-col"><p class="arch-h">Workspace (staging)</p>{step("Sales report", "")}{step("Finance report", "")}{step("Draft report", "not added to the app", "bad")}</div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col arch-col--fabric">
      <p class="arch-h arch-h--light">Workspace app</p>
      {step("Audience: Sales", "sales report only", "dark")}
      {step("Audience: Finance", "finance report only", "dark")}
      {step("Audience: Directors", "both reports", "dark")}
    </div>
    <div class="arch-arrow" aria-hidden="true"></div>
    <div class="arch-col"><p class="arch-h">Readers see</p>{step("Sales group", "1 report", "good")}{step("Finance group", "1 report", "good")}{step("Directors group", "2 reports", "good")}</div>
  </div>
  <figcaption>One workspace, one app, three audiences. Builders work in the workspace. Readers see only the reports chosen for their audience, and changes reach them when you select Update app.</figcaption>
</figure>''',

    "pbi-share-licences": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("What a reader needs, by where the content is held", ["content is held in", "reader needs"], [["Pro workspace", "Pro or Premium Per User licence"], ["Premium Per User workspace", "Premium Per User licence"], ["Fabric capacity smaller than F64", "Pro or Premium Per User licence"], ["Premium capacity, or Fabric F64 or larger", "Free licence is enough"]], hl=(3,))}
  </div>
  <figcaption>The reader's licence depends on where the report and its semantic model are held. Only the last row (highlighted) lets people read reports with a free licence.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric capacity throttling
    "fabric-throttle-stages": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label"><span>Throttling stages</span><em>How much future capacity you have already used</em></div>
    {flow(step("Up to 10 minutes", "overage protection: no throttling", "good"), step("10 to 60 minutes", "interactive delay: 20 seconds per request", "gold"), step("60 minutes to 24 hours", "interactive rejection: reports fail, refreshes still run", "bad"), step("Over 24 hours", "background rejection: all requests rejected", "bad"))}
  </div>
  <figcaption>The four stages in Microsoft's throttling policy. The more future capacity your capacity has already borrowed, the harder Fabric pushes back. People viewing reports feel it first; scheduled refreshes and other background jobs are only stopped at the last stage.</figcaption>
</figure>''',

    "fabric-throttle-fixes": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("What to do about throttling", ["option", "what it does", "best when"], [["Optimise the items", "Makes each refresh and query use less compute", "Always, before anything else"], ["Scale up the SKU", "Adds capacity units to the same capacity", "Usage has grown for good"], ["Scale out", "Moves some workspaces to another capacity", "One team or workload crowds out the rest"], ["Surge protection", "Limits background jobs so reports keep working", "Refreshes are squeezing out report users"], ["Pause and resume (F SKUs)", "Clears throttling straight away, but bills the borrowed usage", "Emergency only"]], hl=(0,))}
  </div>
  <figcaption>Five ways to deal with throttling, based on Microsoft's capacity guidance. Optimising your items (highlighted) comes first, because a bigger capacity only buys time if a few heavy items are the real problem.</figcaption>
</figure>''',
    # ---------------------------------------------------------------- sql cohort retention
    "sql-cohort-steps": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label"><span>Cohort retention</span><em>One query, four steps</em></div>
    {flow(step("1. First order", "earliest completed order per customer"), step("2. Month number", "months since that first order"), step("3. Count", "distinct customers per cohort and month"), step("4. Percentage", "each month &divide; month 0", "gold"))}
  </div>
  <figcaption>How the query works, in order. Each customer's first order sets their cohort, every order gets a month number, customers are counted for each cohort and month, and each count is divided by the cohort's starting size.</figcaption>
</figure>''',

    "sql-cohort-triangle": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Result: % of each cohort buying again (data to 30 April 2026)", ["cohort", "customers", "month 1", "month 2", "month 3"], [["Jan 2026", "4", "50%", "50%", "25%"], ["Feb 2026", "4", "25%", "50%", '<span class="null">not yet</span>'], ["Mar 2026", "2", "50%", '<span class="null">not yet</span>', '<span class="null">not yet</span>']], hl=(1,))}
  </div>
  <figcaption>Each row is one group of customers, followed across the months after their first order. Newer cohorts have fewer months of history, so the table forms a triangle. Only one of February's four customers (highlighted) bought again in March, but two bought in April.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- power bi relationships
    "pbi-rel-filter-flow": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label fig-label--good"><span>With a relationship</span><em>Customer filters Sales</em></div>
    {flow(step("Slicer", "Region = North"), step("Customer table", "finds North's customer keys"), step("Relationship", "one-to-many, Single direction", "good"), step("Sales table", "keeps North's sales only"), step("Total Sales", "North's figure", "good gold"))}
  </div>
  <div class="fig-row">
    <div class="fig-label fig-label--bad"><span>No relationship</span><em>The filter stops</em></div>
    {flow(step("Slicer", "Region = North"), step("Customer table", "finds North's customer keys"), step("No line", "filter has nowhere to go", "bad"), step("Sales table", "not filtered", "bad"), step("Total Sales", "grand total on every row", "bad"))}
  </div>
  <figcaption>The same slicer, two models. With a one-to-many relationship, the filter on Customer flows along the line to Sales. Without one, Sales is never filtered, so every region shows the grand total.</figcaption>
</figure>''',

    "pbi-rel-active-inactive": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Two dates, one Date table", ["relationship", "line in model view", "used by"], [["Sales[Order Date] &rarr; 'Date'[Date]", "Solid (active)", "Slicers, visuals and every measure by default"], ["Sales[Ship Date] &rarr; 'Date'[Date]", "Dashed (inactive)", "Only measures that call USERELATIONSHIP"]], hl=(1,))}
  </div>
  <figcaption>Only one relationship between two tables can be active. Order date drives the report by default. Ship date (highlighted) is available too, but only inside a measure that switches it on with USERELATIONSHIP.</figcaption>
</figure>''',

    "pbi-rel-checklist": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("What you see, and what to check", ["symptom", "likely cause", "check in model view"], [["Same value on every row", "No relationship, or the filter can't reach the table", "Is there a line, and does the arrow point the right way?"], ["Slicer changes nothing", "Relationship is inactive", "Is the line solid, not dashed?"], ["Numbers look wrong", "Wrong columns related", "Do the two key columns mean the same thing?"], ["Nothing matches at all", "Data types differ", "Are both key columns the same type?"], ["A (Blank) row appears", "Keys with no match on the one side", "Are any keys missing from the lookup table?"]], hl=(0,))}
  </div>
  <figcaption>Five common symptoms and where to look first. The most common one (highlighted), the same number on every row, almost always means a filter can't reach the table being added up.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- fabric delta table maintenance
    "fabric-delta-small-files": f'''
<figure class="fig">
  <div class="fig-row">
    <div class="fig-label fig-label--bad"><span>Before OPTIMIZE</span><em>After weeks of small loads</em></div>
    {flow(step("Load 1", "small file", "bad"), step("Load 2", "small file", "bad"), step("Load 3", "small file", "bad"), step("&hellip; Load 200", "small file", "bad"), step("Every query", "opens hundreds of files", "bad"))}
  </div>
  <div class="fig-row">
    <div class="fig-label fig-label--good"><span>After OPTIMIZE</span><em>Same data, fewer files</em></div>
    {flow(step("Compaction", "rewrites small files into larger ones", "good"), step("Larger files", "same rows, same results", "good"), step("Every query", "opens far fewer files", "good gold"))}
  </div>
  <figcaption>Each load adds new files to a Delta table, so frequent small loads leave lots of small files. OPTIMIZE rewrites them into fewer, larger files. The data doesn't change, but reading it takes less work.</figcaption>
</figure>''',

    "fabric-delta-maintenance-options": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("Which maintenance step does what", ["step", "what it does", "run it"], [["OPTIMIZE", "Combines small files into fewer, larger files so reads are quicker", "After big loads, or when small files build up"], ["OPTIMIZE with V-Order", "Also applies V-Order, a file layout that helps Direct Lake read faster and can compress better, at a small cost to write time", "On tables that Power BI Direct Lake reports read"], ["VACUUM", "Deletes old files the table no longer uses, older than the retention period (seven days by default)", "Regularly, such as weekly"]], hl=(0,))}
  </div>
  <figcaption>The two main maintenance commands, and the V-Order option. OPTIMIZE (highlighted) is the one that makes queries faster. VACUUM saves storage but doesn't speed up reads.</figcaption>
</figure>''',

    # ---------------------------------------------------------------- sql pivot
    "sql-pivot-shapes": f'''
<figure class="fig">
  <div class="tbl-grid">
    {table("Before: one row per region per month", ["region", "month", "value"], [["North", "2026-10", "150"], ["North", "2026-11", "200"], ["North", "2026-12", "150"], ["South", "2026-10", "80"], ["South", "2026-11", "150"], ["South", "2026-12", "90"], ["West", "2026-10", "60"], ["West", "2026-12", "140"]])}
    {table("After: one row per region, one column per month", ["region", "Oct", "Nov", "Dec", "total"], [["North", "150", "200", "150", "500"], ["South", "80", "150", "90", "320"], ["West", "60", "0", "140", "200"]], hl=(2,))}
  </div>
  <figcaption>The same order values in two shapes. On the left, each month is a row. On the right, each month is a column (oct_2026 and so on, shortened here), so you can read across a region at a glance. West had no orders in November, so its November cell (highlighted row) shows 0.</figcaption>
</figure>''',

    "sql-pivot-case-rows": f'''
<figure class="fig">
  <div class="tbl-grid tbl-grid--one">
    {table("How the CASE expressions sort North's four orders", ["month", "amount", "Oct", "Nov", "Dec"], [["2026-10", "120", "120", "0", "0"], ["2026-10", "30", "30", "0", "0"], ["2026-11", "200", "0", "200", "0"], ["2026-12", "150", "0", "0", "150"], ["<strong>SUM</strong>", "<strong>500</strong>", "<strong>150</strong>", "<strong>200</strong>", "<strong>150</strong>"]], hl=(4,))}
  </div>
  <figcaption>Each CASE expression (oct_2026, nov_2026 and dec_2026, shortened here) copies the amount into its own month column and puts 0 everywhere else. GROUP BY region then adds each column up, giving North one row with a total for each month (highlighted).</figcaption>
</figure>''',
}
