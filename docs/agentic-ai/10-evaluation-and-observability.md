---
title: Evaluation and Observability
---

# Evaluation and Observability

A pipeline that breaks usually fails loudly: an exception, a schema mismatch, a missing partition. An LLM
system that gets worse keeps running. It returns slightly worse answers, a few more hallucinations, a SQL query
that's subtly wrong, and no alert fires. A new model version, a prompt tweak, a changed chunking strategy or
new source documents can all cause it.

**Evaluations** catch regressions before deployment. **Observability** shows what actually happens in
production. Both are data problems, and data engineers are often the ones who build them.

## Evaluation sets

An **evaluation set** (or golden set) is a list of realistic inputs with the expected outcome for each. It's a
dataset you own, and it deserves the same care as any other:

- **Built from real usage.** Questions users actually asked, documents that actually arrived, not only examples
  invented by the developer.
- **Covers the hard cases.** Ambiguous questions, questions with no answer in the data, inputs with typos,
  adversarial inputs.
- **Versioned**, and grown over time. Every production failure that someone reports becomes a new test case.
- **Owned with the domain experts**, who know what a correct answer is.

A few dozen good cases are enough to start. A hundred or two cover most applications.

## How to score

From cheapest and most reliable to most flexible:

| Method | How | Use for |
|---|---|---|
| **Programmatic checks** | Code checks the output: valid JSON, expected label, SQL result equals the reference result, cited source exists | Anything with a precise right answer. Use this whenever you can |
| **Reference comparison** | Compare the output with a reference answer, by exact match, overlap or embedding similarity | Extraction, short factual answers |
| **LLM as judge** | Another model grades the output against a rubric ("Is every claim supported by the sources? Answer yes or no and explain") | Open-ended answers, tone, faithfulness |
| **Human review** | Domain experts grade a sample | Calibrating the other methods, high-stakes outputs |

An LLM judge is itself a model that makes mistakes. Before trusting it, have humans grade a sample, measure how
often the judge agrees with them, and refine the rubric until it does. Prefer narrow yes/no questions over
"rate this answer from 1 to 10".

## What to measure

**For RAG**, measure retrieval and generation separately:

- **Retrieval recall@k**: for each question, was the chunk that contains the answer among the top *k*
  retrieved? This needs a test set labelled with the expected chunks or documents.
- **Faithfulness**: is every claim in the answer supported by the retrieved context?
- **Answer correctness**: does the answer match the reference?

**For agents**, look at the whole task:

- **Task success rate** on the evaluation set.
- **Steps, tokens and cost per task**: an agent that succeeds in 25 steps where 5 should do is a problem
  waiting to happen.
- **Tool error rate**, per tool. A tool that fails often usually has a confusing description or schema.
- **Latency**, end to end.

**For batch LLM steps**, the classic metrics apply: accuracy, precision and recall per class against human
labels, plus the schema validation failure rate.

Run the evaluation set automatically in CI whenever the prompt, model, tools, chunking or retrieval settings
change, and compare scores with the previous version before merging.

## Tracing

In production, log each request as a **trace**: one record for the whole request, with a **span** for every
step inside it, such as retrieval, each LLM call, and each tool call. For every span, record:

- Inputs and outputs (prompt, retrieved chunk IDs, tool arguments and results, response).
- Model ID and prompt version.
- Input and output tokens, and the resulting cost.
- Latency, and errors or retries.
- The user or tenant, and the session or conversation ID.

When a user reports a wrong answer, the trace shows whether retrieval missed the right document, a tool
returned an error, or the model ignored the context, instead of leaving you to guess.

![A 7.8-second trace for the question "Why did revenue drop yesterday?", with spans on a time axis: vector search, LLM call 1, a run_sql tool call that fails because a column does not exist, LLM call 2 that fixes the query, a successful run_sql call returning 31 rows, and LLM call 3 with the final answer. Each span shows what was recorded, such as tokens, prompt version and the error](./img/trace-spans.excalidraw.svg)

OpenTelemetry has semantic conventions for generative AI spans, and dedicated tools (Langfuse, LangSmith, Arize
Phoenix, MLflow Tracing, and others) store and display traces. Whatever you use, export traces to your
warehouse as well. Questions like "cost per tenant per day" or "which tool fails most after the last release"
are plain SQL there:

```sql
SELECT date_trunc('day', started_at) AS day,
       tool_name,
       count(*)                                  AS calls,
       avg(CASE WHEN error IS NOT NULL THEN 1 ELSE 0 END) AS error_rate,
       sum(cost_usd)                             AS cost_usd
FROM agent_spans
WHERE span_type = 'tool'
GROUP BY 1, 2
ORDER BY 1 DESC, error_rate DESC;
```

## Traces are sensitive data

Prompts and responses contain whatever users typed and whatever the agent read: customer records, internal
documents, personal data. Handle trace storage like any sensitive dataset: access control, masking of PII,
a retention period, and inclusion in deletion requests.

## Close the loop

Capture user feedback (thumbs up or down, corrections, "this answer was wrong") and link it to the trace. Review
negative feedback regularly. Each confirmed failure becomes a case in the evaluation set, so the same mistake
gets caught before the next release.
