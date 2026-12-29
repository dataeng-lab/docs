---
title: LLMs in Data Pipelines
---

# LLMs in Data Pipelines

Not every use of an LLM is a chat or an agent. Some of the most useful ones are plain batch transformations:
classify support tickets, extract fields from invoices, normalise free-text addresses, detect PII in comments,
summarise call transcripts. The model becomes one step in a Spark job or an Airflow DAG.

Treat that step like what it is: **a slow, expensive, rate-limited external API that returns slightly
different answers each time.** Everything you already know about calling external APIs from pipelines applies.

## First, check you need one

An LLM is the right tool when the input is unstructured and the rules are too fuzzy to write by hand. It's the
wrong tool when a regular expression, a lookup table or a SQL `CASE` does the job. Those are faster, free and
deterministic. A common pattern combines both: rules handle the easy 80 percent, the LLM handles the rest.

## Validate every output

Ask for [structured output](./01-llm-essentials.md#structured-output) and validate it with a schema in your
code:

```python
from typing import Literal, Optional
from pydantic import BaseModel, ValidationError

class TicketLabel(BaseModel):
    category: Literal["billing", "shipping", "product", "other"]
    urgent: bool
    order_id: Optional[str]

def parse(raw: str) -> TicketLabel | None:
    try:
        return TicketLabel.model_validate_json(raw)
    except ValidationError:
        return None
```

Rows that fail validation go to a **quarantine table** with the raw output and the error, not to the target
table, and not silently dropped. Track the failure rate as a data quality metric.

Then validate meaning where you can: does the extracted `order_id` exist in the orders table? Is the extracted
invoice total equal to the sum of the lines?

## Cache and make it idempotent

Re-running a job shouldn't pay for the same calls twice or change results that were already accepted. Cache
each result under a key built from everything that affects it:

```text
cache_key = sha256(model_id + prompt_version + input_text)
```

Before calling the model, look the key up. After a successful call, store the result. Re-runs and backfills
then only call the model for new inputs, and a change of model or prompt version naturally invalidates the
cache, because the key changes.

The cache can be an ordinary table in your lakehouse. It doubles as a history of every output the pipeline
produced.

## Version prompts like code

A prompt change is a logic change (for how to write one, see
[Prompt engineering](./02-prompt-engineering.md)). Keep prompts in the repository, give them a version, review
changes, and run the [evaluation set](./10-evaluation-and-observability.md) before deploying a new one. Write the
model ID and prompt version into each output row:

| ticket_id | category | urgent | model_id | prompt_version | processed_at |
|---|---|---|---|---|---|
| 81723 | billing | true | model-x-2026-05 | v4 | 2026-12-01 03:12:44 |

When someone asks why last month's labels look different from this month's, the answer is in the data.

## Throughput, rate limits and failures

Providers limit requests and tokens per minute. At pipeline scale you'll hit those limits, so plan for them:

- **Control concurrency.** A Spark job with 400 tasks each calling the API in parallel will mostly receive
  "429 Too Many Requests". Limit parallel calls explicitly, with a semaphore or a fixed number of partitions.
- **Retry with exponential backoff and jitter** on rate limits, timeouts and server errors. Don't retry
  validation failures blindly; they usually fail the same way again.
- **Checkpoint progress** so a failure at row 900,000 doesn't restart from row 1. The cache above does this
  for free.
- **Use batch APIs** for anything that isn't urgent. Most providers accept a file of requests and return
  results asynchronously, usually within hours, at a significant discount (often around half price). Nightly
  enrichment jobs are a perfect fit.

## Control cost

- **Estimate before you run.** Count tokens on a sample and multiply (see the example in
  [LLM essentials](./01-llm-essentials.md#tokens)).
- **Process incrementally.** Only new and changed rows, never the full history every day.
- **Send only what's needed.** Strip HTML, boilerplate and irrelevant columns from the input.
- **Use the smallest model that passes your evaluation set.**
- **Use prompt caching** for long, shared instructions at the start of every call.
- **Set a budget alert** on the provider account, and log token counts per run so cost shows up in the same
  dashboards as runtime.

## Measure quality on a sample

You can't review millions of outputs, but you can review a few hundred. Have someone who knows the domain label
a random sample, compare it with the model's output, and track the agreement rate over time. Keep that labelled
sample: it becomes your evaluation set for the next prompt or model change.

## Data protection

Sending data to a model provider is a data transfer. Before the first run, check which fields can leave your
platform, under what agreement, and in which region. Remove or mask fields the task doesn't need. For the
details, see [Security and governance](./11-security-and-governance.md#personal-and-sensitive-data).
