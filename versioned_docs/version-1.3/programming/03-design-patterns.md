---
title: Design Patterns
---

# Design Patterns

A **design pattern** is a proven, reusable solution to a problem that keeps coming up in software design. It
is not a library you install or code you copy. It is a template you adapt to your situation.

Patterns are useful for two reasons:

- **They save you from reinventing solutions** to problems others have already solved well.
- **They give the team a shared vocabulary.** Saying "let's use a Strategy here" conveys a whole design in
  three words.

The classic catalog comes from the book *Design Patterns* (1994) by the "Gang of Four" (GoF). It groups
patterns into three families, based on the problem they solve.

| Family | Question it answers |
|---|---|
| **Creational** | How do I create objects? |
| **Structural** | How do I assemble objects into larger structures? |
| **Behavioral** | How do objects communicate and share responsibilities? |

:::warning
Use a pattern because it solves a problem you actually have, not because it is there. Applied without a
reason, patterns add layers and indirection for nothing. See [KISS](./01-principles/03-kiss.md).
:::

## Creational patterns

These patterns control **how objects are created**, so that the rest of the code doesn't depend on the exact
classes being instantiated.

| Pattern | What it does | Typical use |
|---|---|---|
| **Singleton** | Guarantees a class has only one instance, with a global access point. | A shared configuration or connection pool. Use with care: it is global state in disguise and makes testing harder. |
| **Factory Method** | Lets a function or subclass decide which concrete class to create. | `get_reader("csv")` returns a `CsvReader`, `get_reader("parquet")` a `ParquetReader`. |
| **Abstract Factory** | Creates *families* of related objects that must be used together. | A cloud factory that returns matching storage, queue and secret clients for AWS or for Azure. |
| **Builder** | Builds a complex object step by step, especially when many attributes are optional. | Building a Spark session or an HTTP request with many optional settings. |
| **Prototype** | Creates new objects by copying an existing one. | Cloning a pre-configured job template and changing a few fields. |

**Example: Builder.** It avoids a constructor with ten optional parameters, and the chain of calls reads like
a description. This is exactly how `SparkSession.builder` works in PySpark.

```python
class QueryBuilder:
    def __init__(self, table: str) -> None:
        self._table = table
        self._columns = ["*"]
        self._filters: list[str] = []
        self._limit: int | None = None

    def select(self, *columns: str) -> "QueryBuilder":
        self._columns = list(columns)
        return self

    def where(self, condition: str) -> "QueryBuilder":
        self._filters.append(condition)
        return self

    def limit(self, n: int) -> "QueryBuilder":
        self._limit = n
        return self

    def build(self) -> str:
        sql = f"SELECT {', '.join(self._columns)} FROM {self._table}"
        if self._filters:
            sql += " WHERE " + " AND ".join(self._filters)
        if self._limit is not None:
            sql += f" LIMIT {self._limit}"
        return sql

query = QueryBuilder("orders").select("id", "amount").where("amount > 100").limit(10).build()
```

## Structural patterns

These patterns describe **how classes and objects are combined** into larger structures while keeping them
flexible.

| Pattern | What it does | Typical use |
|---|---|---|
| **Adapter** | Converts one interface into another that the client expects. | Wrapping a third-party SDK so it matches your own `Storage` interface. |
| **Decorator** | Adds behavior to an object or function without changing it. | Adding retries, logging or timing around a function. Python's `@decorator` syntax is built for this. |
| **Facade** | Provides one simple interface to a complex subsystem. | A `DataLake` class with `read()` and `write()` that hides catalogs, paths and formats. |
| **Proxy** | Stands in for another object to control access to it. | Lazy loading, caching, or access checks before calling a remote service. |
| **Composite** | Treats a group of objects the same way as a single object. | A pipeline made of steps, where a step can itself be a sub-pipeline. |

**Example: Adapter.** Your code expects a `read(path)` method. The vendor library has a different API. The
adapter translates, and the rest of your code never sees the vendor's interface.

```python
class VendorClient:  # third-party code you can't change
    def download_object(self, bucket: str, key: str) -> bytes: ...

class VendorStorageAdapter:
    def __init__(self, client: VendorClient, bucket: str) -> None:
        self._client = client
        self._bucket = bucket

    def read(self, path: str) -> bytes:
        return self._client.download_object(self._bucket, path)
```

## Behavioral patterns

These patterns deal with **how objects interact** and how responsibilities are split between them.

| Pattern | What it does | Typical use |
|---|---|---|
| **Strategy** | Makes a family of algorithms interchangeable at runtime. | Choosing a compression codec, a pricing rule or a deduplication method. |
| **Observer** | Notifies a list of subscribers when something happens. | Sending alerts or metrics when a job finishes. Event-driven systems are built on this idea. |
| **Template Method** | Defines the skeleton of an algorithm and lets subclasses fill in specific steps. | A base ETL job with fixed `extract → transform → load` steps, each overridden per source. |
| **Iterator** | Walks through a collection without exposing how it is stored. | Python generators that read a large file chunk by chunk. |
| **Command** | Wraps a request as an object so it can be queued, logged or undone. | Task queues and job schedulers. |
| **Chain of Responsibility** | Passes a request along a chain of handlers until one deals with it. | Middleware, or a sequence of data validation rules. |

**Example: Strategy.** The pipeline doesn't care *how* duplicates are removed. You can swap the strategy
without touching the pipeline, which is the [Open/Closed Principle](./01-principles/01-solid.md) in action.

```python
from typing import Callable

Dedup = Callable[[list[dict]], list[dict]]

def keep_first(rows: list[dict]) -> list[dict]:
    seen, result = set(), []
    for row in rows:
        if row["id"] not in seen:
            seen.add(row["id"])
            result.append(row)
    return result

def keep_latest(rows: list[dict]) -> list[dict]:
    latest = {}
    for row in sorted(rows, key=lambda r: r["updated_at"]):
        latest[row["id"]] = row
    return list(latest.values())

def run_pipeline(rows: list[dict], dedup: Dedup) -> list[dict]:
    return dedup(rows)

run_pipeline(rows, keep_latest)
```

In Python, a strategy is often just a function, as shown here. You don't always need a class per strategy.

## Beyond the Gang of Four

Many other patterns are widely used, especially in data and backend systems:

- **Combinator**: build complex behavior by combining small functions. A typical example is data
  validation, where small checks are chained into a complete validator that can be reused and extended.

  ```python
  def not_null(field):
      return lambda row: row.get(field) is not None

  def positive(field):
      return lambda row: row.get(field, 0) > 0

  def all_of(*checks):
      return lambda row: all(check(row) for check in checks)

  is_valid_order = all_of(not_null("id"), positive("amount"))
  is_valid_order({"id": 1, "amount": 42})  # True
  ```

- **DAO and DTO**: separate data access from business logic, and carry data between layers. See
  [DAO](./04-architectural-design/02-dao.md) and [DTO](./04-architectural-design/03-dto.md).
- **Repository**: a collection-like interface over stored domain objects, common in Domain-Driven Design.
- **Concurrency patterns** such as producer/consumer and thread pools. See [Concurrency](./06-concurrency.md).
