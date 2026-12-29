---
title: Context Engineering
---

# Context Engineering

**Context engineering** is deciding what goes into the model's
[context window](./01-llm-essentials.md#context-window) on each call: which instructions, documents, tool
definitions, results and history, in what form and in what order. The model is stateless, so whatever isn't in
the context doesn't exist for it.

[Prompt engineering](./02-prompt-engineering.md) is one part of this:

| | Prompt engineering | Context engineering |
|---|---|---|
| Question | How do I word the instructions? | What should the model see right now? |
| Covers | System prompt, rules, examples | Also retrieval, tools, tool results, history, memory |
| Changes | When someone edits it | On every call, assembled by code |
| Typical failure | Ambiguous rule | Missing, stale or irrelevant information |

For a single classification call, the prompt is nearly the whole context. For an agent on its twentieth step,
your instructions may be a few percent of it, and the rest was put there by code. That code is a data pipeline:
it selects, filters, transforms and orders data for one consumer.

![Six sources (instructions, tool definitions, retrieved documents, conversation history, tool results and long-term memory) go through your code, which selects, compresses and orders them within a token budget. The result is the context window for one LLM call, with stable content first and the current question last](./img/context-assembly.excalidraw.svg)

## Why not send everything

Windows of a million tokens make it tempting to skip the selection. Three things go wrong:

- **Quality drops.** As the context grows, models get less reliable at finding and using a given fact in it. This
  is often called **context rot**. It's gradual, and it starts well before the window is full.
- **Bad content competes with good content.** An outdated policy next to the current one, or five similar tables
  when one is right, gives the model a chance to pick wrong. An early mistake that stays in the history also
  gets treated as fact later on.
- **Cost adds up.** An agent sends its whole context again at every step. Take 5,000 tokens of instructions and
  tools, and steps that each add 3,000 tokens:

```text
step 1:   5,000 input tokens
step 20:  5,000 + 19 × 3,000 = 62,000 input tokens

total over 20 steps: 20 × 5,000 + 190 × 3,000 = 670,000 input tokens
```

Prompt caching lowers the price of the repeated part, but not its effect on quality.

The goal is **the smallest context that contains everything the next step needs**. Too little is a failure too:
an agent without the definition of "active customer" will make one up.

## Select: load it now or let the agent fetch it

**Load up front** what nearly every request needs: the rules, a short description of the domain, the list of
main tables. In a classic [RAG pipeline](./04-rag-pipelines.md), the retrieved chunks are loaded up front too.

**Load just in time** what depends on the task. Give the agent light references (table names, file paths,
document titles) and tools to open them. It lists the tables, inspects two, and never sees the other 300
schemas.

| | Up front | Just in time |
|---|---|---|
| Latency | One call | Several tool calls |
| Risk | Irrelevant content fills the window | The agent doesn't look, or looks in the wrong place |
| Fits | Small, stable, always needed | Large, or known only once the task is under way |

Most agents on a data platform combine them: a one-page domain guide up front, schemas and query results on
demand.

**Tool definitions count too.** The name, description and schema of every tool are sent on every call. Connecting
several [MCP servers](./07-model-context-protocol.md) can add thousands of tokens before the user has typed
anything, and similar tools are easy to confuse. Expose only the tools the task needs.

## Compress: keep the signal, drop the bulk

In agents, tool results usually take the most space. From the simplest technique to the most involved:

1. **Return less.** Fix it in the tool: a row count and 20 rows instead of 10,000, the failing part of a log
   instead of all of it. See [Designing tools](./05-agents-and-tool-use.md#designing-tools).
2. **Clear old results.** Once the agent has used a result, replace it with a short stub such as "result
   removed, 31 rows, saved as `q_014`". The agent can fetch it again if needed.
3. **Compact the history.** Near a token threshold, ask a model to summarise the conversation, then continue from
   the summary and the last few turns.

Compaction loses information, and you find out which only later. Tell the summariser what must survive:
decisions and their reasons, exact identifiers (table names, run IDs, dates), errors already ruled out, and
what's left to do. Test it on real, long sessions.

## Write: keep state outside the window

A long task needs state that survives compaction. Let the agent write it to a file or a table and read it back:

```text
# Investigation: revenue drop on 2026-12-01
- [done] marts.fct_orders is fresh, loaded at 04:10
- [done] drop is only in country = 'DE' (-92 %), other countries are normal
- [next] check staging.stg_payments for DE, load of 2026-12-01
Ruled out: currency conversion, duplicated orders
```

These notes cost a hundred tokens, where the steps behind them cost tens of thousands. They also let another
session, or a person, pick up the work. When notes are kept across sessions, they become
[long-term memory](./05-agents-and-tool-use.md#memory) and need the same care: isolation per user, correction,
expiry.

## Isolate: split the context

A sub-agent works in its own window and returns only its conclusion. If reading 40 log files takes 100,000
tokens, the main agent receives a 500-token summary and its context stays clean.

The sub-agent knows only what it was told, so write its task like a ticket for a new colleague: the goal, what's
already known, and what to return. The other costs are covered in
[Multi-agent systems](./05-agents-and-tool-use.md#multi-agent-systems).

## Order: stable first, current last

- **Stable content first** (instructions, tool definitions, domain guide), and variable content after it. Prompt
  caching works on an identical prefix, so a timestamp in the first line of the system prompt stops everything
  after it from being reused.
- **Append rather than edit.** Changing an old message invalidates the cache from that point on. When you clear
  or compact, do it occasionally and in large batches, not a little at every step.
- **The current question at the end**, after long documents rather than before them.
- **Label each piece** with its source and date, so the model can cite it and prefer the recent one.

## Assembling a context

For a question-answering assistant, the assembly fits in one function. It has a budget, it filters by user, and
it records what it included:

```python
def build_context(question: str, history: list, user: User, budget: int = 8_000):
    parts, used = [], []
    remaining = budget - count_tokens(question)

    recent = trim_to_tokens(history, max_tokens=2_000)       # keeps the newest turns
    remaining -= count_tokens(recent)

    # best chunks first, already filtered by what this user may read
    for chunk in search(question, groups=user.groups, limit=20):
        text = f"[{chunk.doc_id}, updated {chunk.updated_at}]\n{chunk.text}"
        size = count_tokens(text)
        if size > remaining:
            break
        parts.append(text)
        used.append(chunk.id)
        remaining -= size

    log_context(question=question, chunk_ids=used, tokens=budget - remaining)
    sources = "\n\n".join(parts)
    return [
        {"role": "system", "content": SYSTEM_PROMPT},        # stable, so it can be cached
        *recent,
        {"role": "user", "content": f"Sources:\n{sources}\n\nQuestion: {question}"},
    ]
```

The budget is a design decision, not the model's limit. Set it by measuring: raise it until your
[evaluation](./10-evaluation-and-observability.md) score stops improving.

## The data engineer's part

Most of a good context is prepared long before the call:

- **Freshness.** The model can't tell that a document is outdated unless the index says so.
- **One source of truth.** Deduplicate, and mark tables and documents as certified or deprecated. Contradictions
  in your data become contradictions in the context.
- **Useful metadata.** [Descriptions](./08-agents-on-the-data-platform.md#metadata-is-the-prompt), owners, dates
  and units are what make selection possible.
- **Permissions.** Filter before content enters the context. Once it's there, assume the user can get it out.
- **Trust.** Everything in the context can influence the model, including text written by third parties. See
  [Prompt injection](./11-security-and-governance.md#prompt-injection).

## When the agent gets it wrong

Open the [trace](./10-evaluation-and-observability.md#tracing) and read exactly what the model received at the
step that failed. Then ask: **could a person have answered correctly from this text alone?**

| What you find in the context | Problem | Fix |
|---|---|---|
| The needed fact isn't there | Selection | Retrieval, a new tool, or load it up front |
| It's there, among lots of noise | Too much context | Smaller results, fewer chunks, clear old results |
| Two versions disagree | Source data | Deduplicate, remove stale content, add dates |
| It was there earlier, then disappeared | Compaction | Say what the summary must keep, or write notes |
| An early mistake keeps being repeated | Polluted history | Correct it explicitly, or start again from clean notes |
| Everything is there and it's clear | Prompt or model | [Improve the prompt](./02-prompt-engineering.md#improve-it-step-by-step), or try a stronger model |

Start simple: clear instructions, a few good tools, small results. Add compaction, notes or sub-agents when a
trace shows you need them.
