---
title: Agents on the Data Platform
---

# Agents on the Data Platform

Sooner or later someone asks for an agent that answers business questions from the warehouse, or one that
helps the data team triage pipeline failures. Both are possible. Both depend far more on the state of your
metadata and permissions than on the model.

## Text-to-SQL

**Text-to-SQL** means the model writes a SQL query from a question in plain language, runs it through a tool,
and answers from the result. Current models write correct SQL easily. What they can't guess is your business:

- **Which table is the right one.** There are four tables with "orders" in their name. One is the cleaned,
  deduplicated mart; the others are raw, staging, or deprecated.
- **What a metric means.** "Active customers" might mean a purchase in the last 90 days, a login in the last 30,
  or a non-cancelled subscription. Every team has a definition, and they rarely match.
- **The grain and the join paths.** Joining orders to order lines and then summing order totals counts each
  order once per line. The SQL runs, the number is wrong, and nobody notices.
- **Data quirks.** Test accounts to exclude, amounts stored in cents, a status code that changed meaning in
  2023.

None of this is in the column names. It has to come from somewhere.

## Metadata is the prompt

Whatever the agent knows about your data comes from what your tools return: table and column descriptions,
sample values, documented relationships, metric definitions. **The quality of your catalog becomes the quality
of the agent's answers.**

Compare what the agent sees with a poor and a good description:

```text
-- Poor
status (varchar)

-- Good
status (varchar): Order lifecycle state. One of: 'pending', 'paid', 'shipped',
  'delivered', 'cancelled', 'refunded'. Revenue reporting counts only 'paid',
  'shipped' and 'delivered'. Before 2023-03-01, refunds were stored as 'cancelled'.
```

Practical steps that pay off immediately:

- Write descriptions for the tables and columns the agent will use, starting with the most-queried ones. Keep
  them in code (dbt YAML, table comments) so they're versioned and reviewed.
- Mark tables as certified, deprecated or internal, and only expose certified ones.
- Provide a short "how to query this domain" note: the main tables, how they join, common filters.
- Include a few example questions with the correct SQL. Examples teach the model your conventions faster than
  rules.

## Use a semantic layer for metrics

A **semantic layer** defines metrics, dimensions and join paths once, in code: `revenue` is the sum of
`total_amount` on paid, shipped and delivered orders, excluding test accounts. Tools like the dbt Semantic Layer,
Cube or LookML compile a request ("revenue by country for last month") into correct SQL.

When an agent queries through a semantic layer, it picks metrics and dimensions instead of writing joins and
filters. It can't get the definition of revenue wrong, because it doesn't define it. Its numbers match the
dashboards.

A good split: **business metrics through the semantic layer, exploratory questions through raw SQL** on a
curated set of tables, clearly labelled as such in the answer.

## Curate what the agent can see

Don't point an agent at the whole warehouse. Give it the **gold or mart layer**: clean, documented,
business-level tables. Raw and staging zones have duplicates, cryptic names and unparsed fields that lead to
plausible but wrong answers. If the marts aren't enough, create views designed for the agent, with friendly
names and the business rules already applied.

## Guardrails on execution

Assume the agent will at some point write a query that is wrong, huge, or harmful, whether by mistake or
because something it read told it to. Limit the damage in the platform, not in the prompt:

- **Read-only role** with access only to the curated schemas.
- **Run as the user** where possible, so row-level security, column masking and audit logs apply to them.
- **Statement timeout** and **result row limit**.
- **Cost limits**: a maximum bytes scanned per query, or a dedicated small compute warehouse or queue for agent
  workloads, so they can't starve production jobs.
- **Parse the SQL before running it** and reject anything that isn't a single `SELECT`.

In PostgreSQL, for example:

```sql
CREATE ROLE agent_reader LOGIN PASSWORD '...';
GRANT USAGE ON SCHEMA marts TO agent_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA marts TO agent_reader;
ALTER ROLE agent_reader SET default_transaction_read_only = on;
ALTER ROLE agent_reader SET statement_timeout = '30s';
```

Cloud warehouses have equivalents: per-query byte limits, resource monitors, workload management queues.

## Show the work

Return the SQL (or the semantic layer request) with every answer, along with the tables used. Users who know
the data catch mistakes in seconds, and you get a log to debug and evaluate from. An answer without its query
is a number nobody can verify.

## Evaluating text-to-SQL

Build a set of real questions with known correct answers, written with the people who own the data. Compare
**results**, not SQL text: two very different queries can both be right. Re-run the set whenever you change the
model, the prompt, the tools or the metadata. Your metadata improvements show up directly in the score.

## Other agents on the platform

The same building blocks (tools over your systems, good metadata, read-only defaults) support other useful
agents:

- **Pipeline failure triage**: read the failed task's logs, check recent code changes and upstream freshness,
  look at lineage for impact, and draft a summary for the on-call engineer.
- **Data quality investigation**: when a check fails, compare distributions with previous loads and find which
  source or partition introduced the problem.
- **Documentation**: draft column descriptions from code, samples and lineage for a human to review and commit.

Keep humans in charge of anything that changes state: rerunning jobs, backfilling, modifying tables. An agent
that proposes a fix with the exact command is already a big time saver.
