---
title: Data Architecture
---

# Data Architecture

**Data architecture** is the plan for how data moves through an organization: where it comes from, how it is
ingested, where it is stored, how it is transformed, and how people and systems consume it. It is the
blueprint. The tools (Spark, Kafka, a warehouse) are how the blueprint gets built.

## Where it fits

Data architecture is one part of **enterprise architecture**, next to:

- **Business architecture**: what the organization does and how it creates value.
- **Application architecture**: the software systems and how they interact.
- **Technical architecture**: the infrastructure underneath (networks, servers, cloud services).

Data architecture itself has two sides:

| | Operational architecture | Technical architecture |
|---|---|---|
| **Answers** | *What* needs to happen | *How* it will happen |
| **Examples** | "Sales data must be available to finance by 8 a.m.", "Customer data must stay in the EU" | "Orders are ingested from PostgreSQL with CDC into Kafka, then loaded into Iceberg tables every 15 minutes" |

A good architecture serves the business need first, then picks the technology.

## What makes an architecture good

A good data architecture is **flexible** and **easy to maintain**. Requirements change, data volumes grow, and
tools come and go. An architecture that can only survive by never changing is a bad one.

The principles below are inspired by the AWS Well-Architected Framework and Google Cloud's principles for
cloud-native architecture.

### 1. Choose common components wisely

Some components are shared by many teams: object storage, a streaming platform, an orchestrator, a catalog.
Pick them carefully, because they are expensive to replace and everyone depends on them. Prefer components
that are widely known, well supported, and fit most use cases, rather than the perfect tool for one team.

### 2. Plan for failure

Every component will fail at some point: disks die, networks split, a cloud region goes down. Design so that
a failure is survivable. Four terms help you reason about it:

| Term | Meaning | Example |
|---|---|---|
| **Availability** | Percentage of time the system is usable | 99.9% means about 8.7 hours of downtime per year |
| **Reliability** | How likely the system is to do its job correctly over a period | A pipeline that produces correct results 99.99% of runs |
| **RTO** (Recovery Time Objective) | How long you can afford to be down | "The dashboard must be back within 1 hour" |
| **RPO** (Recovery Point Objective) | How much data you can afford to lose | "We can lose at most 5 minutes of events" |

RTO and RPO drive cost: near-zero values require replication across zones or regions, which is expensive.
Agree on them with the business instead of guessing.

### 3. Architect for scalability

A scalable system grows with demand (**scale up** or **scale out**) and, just as important, shrinks when
demand drops (**scale down**) so you stop paying for idle resources. Managed and serverless services make
both directions much easier.

### 4. Architecture is leadership

The architect's job is not only to draw diagrams. It is to make decisions, explain trade-offs, mentor the
team, and get buy-in. A brilliant design nobody understands or accepts will not be built.

### 5. Always be architecting

Architecture is never finished. Review it regularly as the business and the technology evolve, and make
changes in small, reversible steps.

### 6. Prefer reversible decisions

Some decisions are hard to undo (a proprietary storage format, a data model used by 50 dashboards). Others
are easy to reverse (a library, a cluster size). Spend your time on the irreversible ones, and keep options
open by favoring open formats and loose coupling.

## Managing risk

Big data projects fail more often for human and organizational reasons than for technical ones. Identifying
risks early is part of the architecture work.

### Kinds of risk

- **Technology risk**: a component is immature, two components don't integrate well, or the team has never
  used the technology.
- **Team risk**: skills gaps, dependency on another team, or a single person who holds critical knowledge.
- **Requirements risk**: the problem is poorly defined, or keeps changing.

### How to contain it

1. **Break the architecture into components** so that a problem stays contained in one place:
   - data ingestion,
   - data storage,
   - data processing,
   - data serving,
   - access patterns (SQL over JDBC/ODBC, REST APIs, files).
2. **Give each component a clear owner**, so nothing falls between teams.
3. **Prototype the riskiest part first.** If the whole design depends on a new technology, test it with real
   data before committing.

## The CAP theorem

When data is spread across several machines, the network between them can fail. The **CAP theorem** says
that during such a network **partition**, a distributed system must choose between:

- **Consistency (C)**: every read returns the most recent write, on every node.
- **Availability (A)**: every request gets a response, even if some nodes are unreachable.

**Partition tolerance (P)** is not optional in practice: networks do fail. So the real choice is what happens
during a failure:

| Choice | Behavior during a partition | Typical systems |
|---|---|---|
| **CP** | Refuses some requests rather than return stale data | HBase, ZooKeeper, etcd, most relational databases in a cluster |
| **AP** | Keeps answering, possibly with stale data, and reconciles later (eventual consistency) | Cassandra, DynamoDB (default), CouchDB |

When there is no failure, a system can be both consistent and available. CAP only describes the trade-off
when things go wrong. Many modern databases let you tune this per query (for example, Cassandra's
consistency levels).

## Related pages

- [Choosing Tools](./02-choosing-tools.md): turning the architecture into concrete technology choices.
- [Data Lakes and Lakehouses](../02-storage/02-data-lake.md): common storage architectures, including
  Lambda and Kappa.
