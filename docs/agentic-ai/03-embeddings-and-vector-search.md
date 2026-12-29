---
title: Embeddings and Vector Search
---

# Embeddings and Vector Search

Keyword search finds documents that contain the words you typed. Semantic search finds documents that mean
what you asked, even with different words: "how do I get my money back" should match a page titled "Refund
policy". Embeddings make that possible.

## Embeddings

An **embedding** is a fixed-length list of numbers (a vector) that an embedding model produces from a piece of
text, an image, or another object. Typical sizes are a few hundred to a few thousand dimensions. The model is
trained so that items with similar meaning get vectors that are close to each other.

![An embedding model turns each input into a vector of the same fixed length. "How do I get my money back?" and "Refund policy" get similar numbers and land close together in vector space, while "Parquet file format" lands far away](./img/embeddings.excalidraw.svg)

Closeness is measured with:

- **Cosine similarity**: the angle between two vectors, ignoring their length. The most common choice for text.
- **Dot product**: equivalent to cosine when vectors are normalised to length 1, and slightly cheaper.
- **Euclidean (L2) distance**: the straight-line distance.

Use the metric the embedding model was trained for. Its documentation says which one.

Three facts that matter more than the maths:

1. **Vectors from different models are not comparable.** You can't search an index built with model A using a
   query embedded with model B. Changing the embedding model means re-embedding everything.
2. **Store the model name and version with every vector.** Without it, you can't tell which rows need
   re-embedding after an upgrade, or why search quality changed.
3. **Embeddings are lossy.** Exact identifiers (product codes, error codes, people's names, SQL column names)
   are often matched poorly. That's why [hybrid search](#hybrid-search) exists.

## Nearest-neighbour search

Searching means finding the *k* vectors closest to the query vector. Comparing the query against every stored
vector (**exact** or brute-force search) is accurate but scales linearly: fine for thousands of vectors, too slow
for hundreds of millions.

**Approximate nearest neighbour (ANN)** indexes trade a little accuracy for a lot of speed. The ones you'll
meet most often:

| Index | How it works | Trade-off |
|---|---|---|
| **HNSW** | A multi-layer graph where each vector links to its neighbours; search walks the graph | Fast and accurate, but the graph lives in memory and builds slowly |
| **IVF** | Vectors are grouped into clusters; a query only scans the closest clusters | Lighter on memory, faster to build; accuracy depends on how many clusters you probe |
| **Quantization** (PQ, scalar, binary) | Compresses vectors to fewer bits | Cuts memory several times over, at some cost in accuracy; often combined with HNSW or IVF |

![Exact search compares the query with all 14 vectors and returns the true 3 nearest. ANN with an IVF index compares it only with the 5 vectors in the closest cluster: much faster, but it misses one true neighbour in a skipped cluster, so recall is 2 of 3](./img/nearest-neighbour-search.excalidraw.svg)

The quality measure for ANN is **recall**: the share of the true nearest neighbours the index actually returns.
Every index has parameters that trade recall against latency (`ef_search` for HNSW, `nprobe` for IVF). Measure
recall on your data instead of trusting defaults.

**Sizing.** A float32 vector takes 4 bytes per dimension. One million 1,024-dimension vectors is about 4 GB of
raw vectors before index overhead. At 100 million, memory becomes the main cost driver, and quantization or
disk-based indexes become necessary.

## Where to store vectors

| Option | Examples | Good fit when |
|---|---|---|
| Extension of a database you already run | pgvector for PostgreSQL, k-NN in OpenSearch or Elasticsearch | Up to a few million vectors, you want transactions, joins and one less system to operate |
| Dedicated vector database | Qdrant, Milvus, Weaviate, Pinecone | Large scale, heavy filtering, high query rates, or advanced index options |
| Vector functions in the warehouse or lakehouse | Vector search features of the major cloud warehouses and lakehouse platforms | The data already lives there and query latency of a second or more is acceptable |

Start with the simplest option that fits. Many teams run pgvector for a long time before they need a dedicated
system.

Here is a typical chunk table with pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE doc_chunks (
    chunk_id          text PRIMARY KEY,       -- e.g. doc_id || ':' || chunk_index
    doc_id            text        NOT NULL,
    chunk_index       int         NOT NULL,
    content           text        NOT NULL,
    embedding         vector(1024) NOT NULL,
    embedding_model   text        NOT NULL,
    source_url        text,
    source_updated_at timestamptz NOT NULL,
    allowed_groups    text[]      NOT NULL     -- copied from the source system's permissions
);

CREATE INDEX ON doc_chunks USING hnsw (embedding vector_cosine_ops);
```

And a query that returns the five closest chunks the user is allowed to see (`<=>` is pgvector's cosine
distance operator, `&&` means "arrays overlap"):

```sql
SELECT chunk_id, content, source_url
FROM doc_chunks
WHERE allowed_groups && ARRAY['finance', 'all-staff']
ORDER BY embedding <=> $1      -- $1 is the query embedding
LIMIT 5;
```

## Filtering

Real queries combine similarity with filters: only this tenant, only documents from the last year, only what
this user may read. How the store applies filters matters:

- **Post-filtering** runs the vector search first, then drops results that fail the filter. If the filter is
  selective, you can end up with 1 result out of the 5 you asked for, or none.
- **Pre-filtering** (or filtering during the index walk) applies the filter while searching, so you get *k*
  results that all match. Check that your store does this, especially for permission filters.

![Post-filtering: the vector search returns the top 5 documents, then drops those not in tenant acme, leaving 1 of the 5 requested results. Pre-filtering: the search only considers acme documents, so it returns 5 results that all match](./img/vector-filtering.excalidraw.svg)

Keep filter fields (tenant, permissions, dates, document type) as metadata next to the vector, not in a separate
system you join afterwards.

## Hybrid search

Embeddings are good at meaning and bad at exact tokens. Keyword search (BM25) is the opposite. **Hybrid
search** runs both and merges the results, usually with **reciprocal rank fusion**: each document gets a score
based on its rank in each list, so a document ranked well by both comes out on top.

Use hybrid search as the default when users type identifiers, codes or names. It costs little and fixes a whole
class of "the answer was right there and it didn't find it" problems.

## Re-ranking

The first retrieval step is tuned for speed. A **re-ranker** (a cross-encoder model that reads the query and
each candidate together) is slower but much better at judging relevance. A common pattern: retrieve 50
candidates with hybrid search, re-rank them, keep the top 5 for the prompt.
