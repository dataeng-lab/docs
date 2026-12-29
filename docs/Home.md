---
sidebar_position: 1
title: Welcome
---

# DataEngLab Docs

**DataEngLab Docs** is a practical knowledge base for data engineers. It explains how modern data platforms work,
from the code you write to the systems that store, process and protect data, in plain language and with real
examples.

You can read it from start to finish, or jump straight to the topic you need today.

## What you'll find here

| Section | What it covers | Start here if you want to... |
|---|---|---|
| [Data](./data/) | Data architecture, ingestion, modeling, storage (HDFS, data lakes, lakehouses), Parquet and Avro, Apache Spark, Apache Kafka, Apache Iceberg, and data governance | design pipelines and understand the tools that move and process data at scale |
| [Programming](./programming/) | SOLID, DRY, KISS and YAGNI, clean code, design patterns, clean architecture, functional programming, concurrency | write pipeline code that is readable, testable and easy to change |
| [Cloud](./cloud/) | Core cloud concepts and the main services of AWS, Azure and Google Cloud for storage, compute, streaming and analytics | build and run data platforms on a cloud provider |
| [DevOps](./devops/00-introduction.md) | Terraform, Kubernetes, Helm, GitOps, Spark on Kubernetes, HashiCorp Vault | provision infrastructure as code and run workloads on a cluster |
| [Security](./security/) | Identity and access, cryptography, data protection, secrets management, platform security, governance and audit | protect data and pipelines, and meet compliance requirements |
| [Agentic AI](./agentic-ai/00-introduction.md) | LLMs, prompt engineering, embeddings and vector search, RAG pipelines, agents and tool use, context engineering, MCP, text-to-SQL, LLMs in pipelines, evaluation, and AI security | build data for AI agents and expose your platform to them safely |

![The main areas a data engineer works with](/img/home/what-to-learn.png)

## Suggested learning path

If you are new to data engineering, this order builds each topic on the previous one:

1. **[Data fundamentals](./data/01-fundamentals/01-data-architecture.md)**: how a data platform is organized,
   and the vocabulary used everywhere else.
2. **[Programming principles](./programming/01-principles/01-solid.md)**: the habits that keep pipeline
   code maintainable as it grows.
3. **[Storage and file formats](./data/02-storage/02-data-lake.md)**: where data lives and how it is laid out
   on disk.
4. **[Apache Spark](./data/04-apache-spark/01-introduction.md)** and
   **[Apache Kafka](./data/05-apache-kafka/01-concepts.md)**: batch and streaming processing.
5. **[Apache Iceberg](./data/06-apache-iceberg/01-architecture.md)**: turning a data lake into reliable,
   transactional tables.
6. **[Cloud](./cloud/)** and **[Security](./security/)**: running all of this in production, safely.

Experienced engineers can skip around: each page is written to stand on its own, with links to related pages
when a concept comes from elsewhere.

## How the pages are written

- **Plain language first.** Each concept is explained in words before it is shown in code.
- **The why, not just the what.** Pages explain the trade-offs behind each tool and technique, so you can make
  your own decisions.
- **Concrete examples.** Code snippets use Python, SQL or the tool's own CLI, and are kept short.

:::tip Versions
Use the version selector at the top right to switch between the published documentation and **Next**, which
contains work in progress.
:::
