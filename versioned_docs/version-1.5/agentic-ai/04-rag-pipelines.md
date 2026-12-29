---
title: RAG Pipelines
---

# RAG Pipelines

**Retrieval-augmented generation (RAG)** means fetching relevant information at question time and putting it
in the model's context, so the model answers from your data instead of from memory. Almost every internal
assistant ("ask our docs", "ask the runbooks", "ask the contracts") is built this way, and agents use the same
mechanism through a search tool.

## Why RAG is needed

A model on its own can't answer questions about your company reliably:

- **It has never seen your data.** Internal docs, tickets, contracts and tables weren't in its training set.
- **Its knowledge is frozen.** It stops at a training cutoff date, so anything that changed since is missing.
- **It guesses when it doesn't know.** Without the facts in front of it, it produces a plausible answer
  instead of saying it doesn't know (see [hallucinations](./01-llm-essentials.md#hallucinations)).
- **You can't send everything.** Your documents don't fit in the
  [context window](./01-llm-essentials.md#context-window), and sending even part of them on every call would
  be slow and expensive.

RAG solves all four by sending only the few passages that matter for each question. As a bonus, you know which
sources the answer came from, and you can filter them by what the user is allowed to see.

## RAG or fine-tuning?

People often ask whether they should fine-tune a model on their documents instead. For factual knowledge, RAG
is nearly always the better choice:

| | RAG | Fine-tuning |
|---|---|---|
| Updating knowledge | Re-index a document, available in minutes | Retrain the model |
| Deleting knowledge | Delete the chunks | Practically impossible to remove one fact |
| Permissions | Filter per user at query time | Everything in the model is visible to every user |
| Citing sources | Natural: you know which chunks were used | Not possible |
| Good for | Facts, private and changing data | Style, output format, narrow repetitive tasks |

## Two pipelines

A RAG system is two pipelines that share an index:

![Indexing pipeline (offline): sources, extract and clean, chunk, enrich metadata, embed chunks, into a vector and keyword index. Retrieval pipeline (online): question, rewrite, embed, hybrid search with permission filter against the index, re-rank, prompt and LLM, answer with citations](./img/rag-pipeline.excalidraw.svg)

The indexing pipeline is a data pipeline in every sense: it has sources, schedules, incremental loads,
failures and data quality issues. It's also where most RAG quality problems come from.

## Extract

Getting clean text out of sources is harder than it looks:

- **PDFs** lose structure: multi-column layouts get interleaved, tables become a soup of numbers, headers and
  footers repeat on every page. Scanned PDFs need OCR.
- **HTML and wiki pages** carry navigation menus, cookie banners and sidebars that pollute every chunk.
- **Tickets, chats and emails** are full of quoted replies and signatures.
- **Spreadsheets and tables** usually work better kept as structured data and queried with SQL than embedded as
  text.

Look at the extracted text of a sample of documents before tuning anything else. Bad extraction can't be fixed
downstream.

## Chunk

Documents are split into **chunks** because embedding a whole document blurs its meaning into one vector, and
because you only want the relevant parts in the prompt.

- **Too small** (a sentence): chunks lose the context needed to understand them. "It must be renewed every 90
  days" means nothing without knowing what "it" is.
- **Too large** (several pages): the embedding gets diluted, retrieval gets less precise, and each chunk eats
  more of the prompt.

A reasonable starting point is a few hundred tokens per chunk with a small overlap (10 to 15 percent) between
neighbours. Then improve with structure:

- Split on headings and paragraphs rather than at a fixed character count.
- Keep tables, code blocks and list items whole.
- Prepend the document title and section heading to each chunk, so "It must be renewed every 90 days" becomes
  "Security policy > API keys: It must be renewed every 90 days". This one change often improves retrieval more
  than any parameter tuning.

## Enrich and embed

Store with each chunk everything you'll need to filter, cite or debug: document ID, source URL, title, section,
last modified date, owner, language, document type, permissions, the embedding model, and a content hash.

Embedding is the expensive step, so only embed what changed (next section). Embedding APIs accept batches; use
them, and handle rate limits with retries and backoff like any other external API.

## Keep the index in sync

A RAG index is a derived dataset, and like any derived dataset it goes stale. **Stale or deleted content still
in the index is one of the most common causes of wrong answers**: the policy changed last month, but the old
version is still retrieved.

The rules are the same as for any incremental pipeline:

- **Detect changes** with modification timestamps, CDC, webhooks, or a content hash per document.
- **Replace documents atomically.** When a document changes, delete all its chunks and insert the new ones in
  one transaction. Updating chunks one by one leaves orphans when the new version has fewer chunks.
- **Propagate deletions.** If a document is deleted or archived at the source, its chunks must go. A full
  source listing compared with the index catches what change events miss.
- **Propagate permission changes**, even when the content didn't change.

```python
def sync_document(doc, index):
    new_hash = sha256(doc.text)
    if index.get_hash(doc.id) == new_hash and index.get_acl(doc.id) == doc.acl:
        return  # nothing changed

    chunks = chunk(clean(doc.text), title=doc.title)
    vectors = embed([c.text for c in chunks])

    with index.transaction():
        index.delete_where(doc_id=doc.id)
        index.insert([
            make_row(doc, i, c, v, content_hash=new_hash)
            for i, (c, v) in enumerate(zip(chunks, vectors))
        ])
```

**Changing the embedding model** means rebuilding the whole index. Do it blue/green: build the new index next to
the old one, evaluate it, then switch the application to it. That's the same pattern as rebuilding a large table
and swapping a view.

## Retrieve

On the online side:

1. **Rewrite the question** if needed. In a conversation, "and for Germany?" must become "what is the VAT rate
   for Germany?" before searching.
2. **Search** with hybrid search, applying the user's permission filter inside the search.
3. **Re-rank** the candidates and keep the top few.
4. **Build the prompt**: instructions, the chunks with their source IDs, then the question. Tell the model to
   answer only from the provided sources, cite them, and say when they don't contain the answer. See
   [Prompt engineering](./02-prompt-engineering.md) and [Context engineering](./06-context-engineering.md).
5. **Log** the question, retrieved chunk IDs, scores, answer and latency. You'll need them to debug and evaluate.

## When answers are wrong

Most RAG problems can be located by checking whether the right chunk was retrieved:

| Symptom | Likely cause | Where to look |
|---|---|---|
| Right document exists, wrong answer, right chunk not retrieved | Retrieval: chunking, missing hybrid search, query not rewritten | Retrieval logs, recall on a test set |
| Right chunk retrieved, wrong answer | Generation: prompt, too many irrelevant chunks, model too small | Prompt and context |
| Answer based on an outdated version | Sync: updates or deletions not propagated | Indexing pipeline |
| Answer mentions content the user shouldn't see | Permission filter missing or post-filtered | Index metadata and query |
| "I don't know" too often | Chunks too small, top-k too low, filter too strict | Retrieved chunks for those questions |

Measure retrieval separately from answers. A small set of questions labelled with the chunks that should be
found tells you more than any amount of manual testing (see
[Evaluation and observability](./10-evaluation-and-observability.md)).
