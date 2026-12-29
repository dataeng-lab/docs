---
sidebar_position: 0
title: Agentic AI for Data Engineers
---

# Agentic AI for Data Engineers

An **AI agent** is an application in which a large language model (LLM) decides what to do next: which tool to
call, which query to run, whether it has enough information to answer. A chatbot answers from what it already
knows. An agent acts, looks at the result, and acts again until the task is done.

An agent can only be as good as the data and tools it gets, and that's where data engineers come in. Most of the
hard work behind a reliable agent is familiar: ingesting and cleaning documents, keeping indexes in sync with
their sources, exposing well-described tables, enforcing access rules, and monitoring what runs in production.
What's new is that one consumer of your data is now a model that reads text, makes mistakes, and can be
manipulated by the content it reads.

## What changes for a data engineer

| Area | Before | With agents |
|---|---|---|
| Consumers | Dashboards, analysts, ML models | Also LLMs that read data through tools and retrieval |
| Data shapes | Tables, files, events | Also document chunks, embeddings, prompt and response logs, traces |
| Metadata | Nice to have | Part of the prompt: a column description decides whether the agent writes the right query |
| Access control | Per user or per service | Per user *through* an agent, which must never see more than that user |
| Quality | Schema, freshness, volume | Also retrieval relevance and answer correctness |
| Cost | Compute and storage | Also tokens, billed on every call |

## The three jobs

In practice, data engineers end up doing one or more of these:

1. **Building data for AI.** RAG ingestion pipelines, vector indexes, and the datasets used to evaluate models
   and agents.
2. **Exposing the platform to agents.** Tools, MCP servers, semantic layers and read-only roles that let an
   agent query the warehouse or the catalog without putting it at risk.
3. **Using LLMs inside pipelines.** Classification, extraction and enrichment steps that run in Spark or
   Airflow like any other transformation, with the same expectations on idempotency, cost and data quality.

You'll probably also use coding agents to write and review pipeline code. That's a different topic and isn't
covered here.

## How this section is organised

1. **[LLM essentials](./01-llm-essentials.md)**: tokens, context windows, structured output, cost. The
   vocabulary for everything else.
2. **[Prompt engineering](./02-prompt-engineering.md)**: writing instructions a model follows reliably, and
   knowing which problems a prompt can't fix.
3. **[Embeddings and vector search](./03-embeddings-and-vector-search.md)**: how semantic search works and
   where to store vectors.
4. **[RAG pipelines](./04-rag-pipelines.md)**: the ingestion and retrieval pipeline behind most AI assistants.
5. **[Agents and tool use](./05-agents-and-tool-use.md)**: the agent loop, tool design, memory, and when a
   plain workflow is the better choice.
6. **[Context engineering](./06-context-engineering.md)**: choosing what the model sees on each call, and keeping
   long agent runs accurate and affordable.
7. **[Model Context Protocol](./07-model-context-protocol.md)**: the standard way to plug data sources and
   tools into agents.
8. **[Agents on the data platform](./08-agents-on-the-data-platform.md)**: text-to-SQL, semantic layers and
   guardrails on the warehouse.
9. **[LLMs in data pipelines](./09-llms-in-data-pipelines.md)**: using a model as a batch transformation step.
10. **[Evaluation and observability](./10-evaluation-and-observability.md)**: testing non-deterministic
    systems and tracing them in production.
11. **[Security and governance](./11-security-and-governance.md)**: prompt injection, permissions, PII, audit.
12. **[Machine learning background](./12-machine-learning-background.md)**: the classic ML concepts (features,
    leakage, drift) that still apply.

:::note
These pages explain concepts and engineering decisions. They aren't a step-by-step course and they don't teach
a particular framework. Agent frameworks change every few months; the data problems underneath them don't.
:::
