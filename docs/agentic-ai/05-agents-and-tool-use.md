---
title: Agents and Tool Use
---

# Agents and Tool Use

An agent is an LLM running in a loop, calling tools until it decides the task is done. The idea is simple. The
engineering is in the tools, the limits around the loop, and knowing when not to use an agent at all.

## Tool calling

With **tool calling** (also called function calling), you describe functions to the model: a name, a
description, and a JSON schema for the arguments. When the model decides a tool would help, it doesn't answer
with text. It returns a structured request: "call `run_sql` with these arguments".

The model never runs anything itself. **Your code** executes the call, with your code's permissions, and sends
the result back as a new message. Everything an agent can do, it does through code you wrote or installed.

A tool definition looks like this in most APIs:

```json
{
  "name": "get_table_schema",
  "description": "Return the columns of a table in the analytics warehouse, with type and business description. Use it before writing SQL against a table you haven't inspected yet.",
  "input_schema": {
    "type": "object",
    "properties": {
      "table": {
        "type": "string",
        "description": "Fully qualified name, e.g. marts.fct_orders"
      }
    },
    "required": ["table"]
  }
}
```

## The agent loop

Stripped of any framework, an agent is this:

```python
MAX_STEPS = 15

def run_agent(task: str) -> str:
    messages = [{"role": "user", "content": task}]

    for _ in range(MAX_STEPS):
        response = llm.chat(system=SYSTEM_PROMPT, messages=messages, tools=TOOLS)
        messages.append(response.message)

        if not response.tool_calls:          # the model answered: we're done
            return response.text

        for call in response.tool_calls:     # the model wants to act
            try:
                result = TOOL_FUNCTIONS[call.name](**call.arguments)
            except Exception as e:
                result = f"Error: {e}"       # give the error to the model, it can often recover
            messages.append(tool_result(call.id, result))

    raise RuntimeError("Agent stopped: step limit reached")
```

![The agent loop: the task goes to the LLM with the tool list. If the response contains tool calls, your code runs the tools, appends the results or errors to the messages and calls the LLM again. If not, the answer is returned. After MAX_STEPS iterations the loop stops with an error](./img/agent-loop.excalidraw.svg)

Things to notice:

- **The step limit is not optional.** Without it, a confused agent loops forever and you pay for every
  iteration. Add a token or cost budget too.
- **Errors go back to the model as text.** "Column `order_total` does not exist, did you mean `total_amount`?"
  lets the agent fix its query. A crash doesn't.
- **The context grows with each step.** Every tool result stays in `messages` and is re-sent on the next call.
  A tool that returns 10,000 rows will blow the context and the budget in one step.

Frameworks (LangGraph, LlamaIndex, the providers' own agent SDKs, and many others) wrap this loop and add
state, retries, streaming and tracing. They're useful, but learn the loop first: when an agent misbehaves,
this is what you'll be debugging.

## Workflow or agent?

Not every LLM application should be an agent.

- A **workflow** follows steps you defined in advance, some of which call an LLM. "Extract fields from the
  invoice, validate them, load them, flag anomalies" is a workflow. It's a DAG, and you can run it in Airflow.
- An **agent** chooses its own steps. "Find out why yesterday's revenue dashboard dropped 30 percent" is an
  agent task, because what to check next depends on what the previous query showed.

Agents are slower, more expensive, harder to test and less predictable than workflows. Use one only when the
path genuinely can't be known in advance. Many production systems are workflows with a small agentic step
inside, not the other way round.

## Designing tools

The model chooses and uses tools based only on their names, descriptions and results. Tool design is where
most agent quality is won or lost.

**Write descriptions for a newcomer.** Say what the tool does, when to use it, and what it returns. Mention
formats ("dates as YYYY-MM-DD") and limits ("returns at most 100 rows").

**Make tools narrow and purposeful.** `get_failed_runs(pipeline, since)` is easier to use correctly than a
generic `call_airflow_api(path, method, body)`. Fewer, well-chosen tools beat dozens of overlapping ones.

**Return compact, readable results.** Truncate, paginate or summarise. Return a row count and the first 20 rows
rather than everything. Return names along with IDs, so the model doesn't need another call to understand them.

**Make errors actionable.** Say what went wrong and what to try instead.

**Separate reads from writes.** Read tools can run freely. Write tools (trigger a backfill, update a table,
send a message) should be few, idempotent, and often gated behind human approval.

**Enforce limits in the tool, not in the prompt.** "Never delete anything" in the system prompt is a wish. A
read-only database role is a guarantee.

## Memory

- **Short-term memory** is the conversation itself, held in the context. When it gets long, applications drop
  or summarise old turns, or move bulky tool results out of the context and keep only a reference. See
  [Context engineering](./06-context-engineering.md#compress-keep-the-signal-drop-the-bulk).
- **Long-term memory** is information saved across sessions (user preferences, facts learned, past
  resolutions) and retrieved when relevant, usually with the same techniques as RAG.

Long-term memory is a data store like any other. It needs per-user isolation, retention rules, a way to correct
wrong entries, and deletion when a user asks for it.

## Multi-agent systems

A **multi-agent** setup has an orchestrator agent that delegates subtasks to other agents, each with its own
instructions, tools and context. It helps when subtasks are independent and can run in parallel (investigate
five data sources at once), or when one context would get too large.

It also multiplies cost and adds new failure modes: sub-agents miss context the orchestrator had, duplicate
work, or return results that don't fit together. Start with one agent and well-designed tools, and split only
when you can point to the problem it solves.
