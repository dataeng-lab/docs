---
title: LLM Essentials
---

# LLM Essentials

You don't need to know how a transformer is trained to build systems around LLMs. You do need a precise idea of
what goes in, what comes out, and what it costs.

## What an LLM call is

An LLM takes a sequence of text and predicts what comes next, one token at a time.

![The LLM reads the input tokens, gives a probability for every possible next token, picks one, appends it to the input and repeats](./img/next-token-prediction.excalidraw.svg)

Through an API, a call looks like this:

- **Input**: a list of messages, each with a role:
  - *system*: the rules for the whole call, such as "you classify support tickets, answer in JSON".
  - *user*: what the person (or your code) asks.
  - *assistant*: what the model answered in earlier turns.
  - *tool*: the result of a function the model asked to call.
- **Output**: generated text, or a structured request to call a tool.

The model is **stateless**. It remembers nothing between calls. A "conversation" is your application sending
the whole history again on every turn. This has a direct consequence: long conversations get slower and more
expensive with each message, because every past message is billed again.

## Tokens

Models read and write **tokens**, which are chunks of text a few characters long. For English, a token is
roughly 4 characters or three quarters of a word. Other languages, code, JSON and long numbers usually need more
tokens for the same amount of meaning.

![A 34-character English sentence and a 19-character JSON snippet both split into 7 tokens: rare words, numbers and JSON symbols break into smaller pieces, and each token maps to the number the model actually receives](./img/tokens.excalidraw.svg)

Tokens matter because everything is measured in them:

- **Price** is per million input tokens and per million output tokens. Output tokens typically cost several
  times more than input tokens.
- **Limits** are in tokens: the context window, the maximum output length, and rate limits (tokens per minute).
- **Latency** grows with output length, since output is generated token by token.

A quick estimate before running anything at scale saves surprises. Say you want to classify 10 million product
descriptions, with about 200 input tokens (instructions plus the description) and 20 output tokens each:

```text
input:  10,000,000 × 200 = 2,000 M tokens
output: 10,000,000 × 20  =   200 M tokens

at an illustrative $1 / M input and $5 / M output:
2,000 × $1 + 200 × $5 = $3,000 per full run
```

Then ask whether you need a full run every day, or only for new and changed rows.

## Context window

The **context window** is the maximum number of tokens a single call can handle, input and output together.
Current models range from tens of thousands to over a million tokens.

![Input tokens (system prompt, conversation history, tool results, current question) and output tokens (the generated answer) share one context window](./img/context-window.excalidraw.svg)

A large window doesn't mean you should fill it:

- You pay for every token, on every call.
- Latency goes up with input size.
- Models use information less reliably when the relevant part is buried in a very long context.

Sending the 5 most relevant paragraphs usually beats sending the whole document. That's the idea behind
[RAG](./04-rag-pipelines.md).

**Prompt caching** helps when many calls share the same beginning (a long system prompt, a schema description,
a reference document). Providers can cache that prefix and bill it at a fraction of the price on later calls.
To benefit, put the stable content first and the variable content last.

Deciding what earns a place in the window is a topic of its own: see
[Context engineering](./06-context-engineering.md).

## Sampling and determinism

The model picks each token from a probability distribution. **Temperature** controls how adventurous that
choice is: low values favour the most likely token, high values add variety. For data work (extraction,
classification, SQL generation) use a low temperature.

Even at temperature 0, the same input isn't guaranteed to give the same output every time. Treat LLM output
like data from an external system: validate it, store it, and don't assume a re-run reproduces it. If you need
stable results, cache them (see [LLMs in data pipelines](./09-llms-in-data-pipelines.md)).

## Structured output

Free text is hard to load into a table. Most APIs let you ask for output that matches a **JSON schema**, either
directly or by defining a tool whose arguments are the fields you want.

```json
{
  "type": "object",
  "properties": {
    "category": { "type": "string", "enum": ["billing", "shipping", "product", "other"] },
    "urgent": { "type": "boolean" },
    "order_id": { "type": ["string", "null"] }
  },
  "required": ["category", "urgent", "order_id"]
}
```

Schemas make output parseable, not correct. The model can still pick the wrong category or invent an order ID
that isn't in the text. Keep validating values against what you know (does this order ID exist?).

## Hallucinations

A **hallucination** is a fluent, confident answer that is false. It happens because the model generates
plausible text, not retrieved facts. The model also knows nothing about your company's data, and its general
knowledge stops at a ***training cutoff date***.

What reduces hallucinations is mostly a data problem:

- Give the model the facts it needs in the context (retrieval, tool results).
- Ask it to answer only from that context and to say when the information is missing.
- Ask for sources (document IDs, table names) so answers can be checked.
- Validate outputs automatically where you can.

## Choosing a model

Providers offer families of models at different sizes. Larger models reason better and follow complex
instructions more reliably. Smaller ones are faster and much cheaper.

A practical rule: build an evaluation set first (see
[Evaluation and observability](./10-evaluation-and-observability.md)), then use the smallest model that passes
it. A simple classification job rarely needs the largest model; an agent planning multi-step investigations
often does. You can also mix them: a small model routes or filters, a large one handles the hard cases.

Other criteria that often decide the choice before quality does:

- Where the data is allowed to go: a public API, a cloud provider in your region, or a self-hosted open-weight
  model.
- Rate limits and throughput for your volume.
- Support for the features you need: tool calling, structured output, batch APIs, prompt caching.
