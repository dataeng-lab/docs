---
title: SOLID
---

# SOLID

SOLID is a set of five object-oriented design principles collected by Robert C. Martin. Taken together,
they aim at one thing: **code that you can change without breaking something somewhere else**.

When they are ignored, two symptoms appear quickly:

- **Fragility**: a change in one module causes bugs in modules that look unrelated.
- **Rigidity**: a small change forces a cascade of changes across the codebase.

| Letter | Principle | In one sentence |
|---|---|---|
| **S** | Single Responsibility | A class should have only one reason to change. |
| **O** | Open/Closed | Add behavior by adding code, not by editing working code. |
| **L** | Liskov Substitution | A subclass must work wherever its parent is expected. |
| **I** | Interface Segregation | Don't force clients to depend on methods they don't use. |
| **D** | Dependency Inversion | Depend on abstractions, not on concrete implementations. |

The examples below use Python and a small data pipeline that reads, transforms and stores records.

## S: Single Responsibility Principle (SRP)

> A class, module or function should have **one, and only one, reason to change**.

A "reason to change" is really a person or team who might ask for a change. If the data format changes, the
business rules change and the storage changes, and all three land in the same class, that class will be
edited constantly and by everyone.

**Violation:** one class does everything.

```python
class SalesReport:
    def load(self, path: str) -> list[dict]:
        ...  # read a CSV file

    def compute_totals(self, rows: list[dict]) -> dict:
        ...  # business rules

    def save_to_postgres(self, totals: dict) -> None:
        ...  # SQL and connection handling
```

**Applied:** each class has a single job, and the report just coordinates them.

```python
class CsvReader:
    def read(self, path: str) -> list[dict]: ...

class SalesCalculator:
    def totals(self, rows: list[dict]) -> dict: ...

class PostgresWriter:
    def write(self, totals: dict) -> None: ...
```

**How to spot a violation:**

- Long methods that do several things one after another.
- "God classes" with many attributes and many unrelated methods.
- Long `if`/`elif` or `match` blocks that switch on a type or mode.
- A class name with "And" or "Manager" in it is often a hint.

**What you gain:** smaller classes that are easier to read, test and reuse, and changes that stay local.

## O: Open/Closed Principle (OCP)

> Software entities should be **open for extension, but closed for modification**.

Once a piece of code works and is tested, you should be able to add new behavior **without editing it**.
Every edit to working code is a chance to introduce a regression.

**Violation:** every new output format means editing the same function.

```python
def export(data: list[dict], fmt: str) -> None:
    if fmt == "csv":
        ...
    elif fmt == "json":
        ...
    # adding Parquet means touching this function again
```

**Applied:** new formats are new classes. The existing code doesn't change.

```python
from abc import ABC, abstractmethod

class Exporter(ABC):
    @abstractmethod
    def export(self, data: list[dict]) -> None: ...

class CsvExporter(Exporter):
    def export(self, data: list[dict]) -> None: ...

class ParquetExporter(Exporter):  # added later, nothing else edited
    def export(self, data: list[dict]) -> None: ...

def run(data: list[dict], exporter: Exporter) -> None:
    exporter.export(data)
```

**How to apply it:** polymorphism (subclasses or protocols), the **Strategy** pattern, or simply passing
functions as parameters. Inheritance works too, but it couples the child tightly to its parent, so prefer
composition when you can.

## L: Liskov Substitution Principle (LSP)

> If `S` is a subtype of `T`, then objects of type `T` can be replaced by objects of type `S`
> **without breaking the program**.

Inheritance should model "behaves like", not just "is a kind of" in everyday language. Before you create a
subclass, ask: **"Can this be substituted for its parent everywhere?"**

**Classic violation:** an ostrich is a bird, but it can't fly.

```python
class Bird:
    def fly(self) -> None: ...

class Ostrich(Bird):
    def fly(self) -> None:
        raise NotImplementedError("Ostriches can't fly")  # breaks callers that expect any Bird to fly
```

Any code that loops over a list of `Bird` objects and calls `fly()` now crashes. The fix is to model the
hierarchy correctly, for example a `Bird` base class without `fly()` and a separate `FlyingBird` subclass.

**Signs of a violation:**

- A subclass raises `NotImplementedError` for a method it inherited.
- A subclass silently ignores a method (empty body).
- Callers check `isinstance(x, SomeSubclass)` before calling a method. This is the opposite of
  **"Tell, don't ask"**: you should be able to tell an object what to do without first checking what it is.

**How to apply it:** keep base classes small and focused, and make sure each subclass honors the full
contract of its parent (same inputs accepted, same kind of outputs, no new surprising exceptions).

## I: Interface Segregation Principle (ISP)

> Clients should not be forced to depend on methods they do not use.

Large "do-everything" interfaces force every implementation to provide methods that make no sense for it.

**Violation:** a storage interface that not every storage can satisfy.

```python
class Storage(ABC):
    @abstractmethod
    def read(self, key: str) -> bytes: ...
    @abstractmethod
    def write(self, key: str, data: bytes) -> None: ...
    @abstractmethod
    def delete(self, key: str) -> None: ...

class PublicHttpSource(Storage):
    def read(self, key: str) -> bytes: ...
    def write(self, key: str, data: bytes) -> None:
        raise NotImplementedError  # read-only source
    def delete(self, key: str) -> None:
        raise NotImplementedError
```

**Applied:** split the interface into small, cohesive pieces and combine them as needed.

```python
class Readable(ABC):
    @abstractmethod
    def read(self, key: str) -> bytes: ...

class Writable(ABC):
    @abstractmethod
    def write(self, key: str, data: bytes) -> None: ...

class PublicHttpSource(Readable): ...
class S3Bucket(Readable, Writable): ...
```

**Signs of a "fat" interface:** many methods, methods that don't fit its main purpose (low cohesion), and
implementations that throw exceptions or leave methods empty.

## D: Dependency Inversion Principle (DIP)

> High-level modules should not depend on low-level modules. **Both should depend on abstractions.**

Your business logic (high level) should not know whether data lives in PostgreSQL, S3 or a CSV file (low
level). Otherwise, changing the database means rewriting the business logic, and testing it requires a real
database.

**Violation:** the pipeline creates its own database connection.

```python
class DailyPipeline:
    def __init__(self) -> None:
        self.db = PostgresClient(host="prod-db")  # hard-wired dependency

    def run(self) -> None:
        rows = self.db.query("SELECT * FROM sales")
        ...
```

**Applied:** the pipeline depends on an abstraction, and the concrete implementation is **injected** from the
outside.

```python
from typing import Protocol

class SalesSource(Protocol):
    def fetch_sales(self) -> list[dict]: ...

class DailyPipeline:
    def __init__(self, source: SalesSource) -> None:
        self.source = source

    def run(self) -> None:
        rows = self.source.fetch_sales()
        ...

# Production
DailyPipeline(PostgresSalesSource(host="prod-db")).run()
# Tests
DailyPipeline(InMemorySalesSource([{"amount": 10}])).run()
```

Three terms are often confused:

- **Dependency Inversion** is the principle: depend on abstractions.
- **Dependency Injection** is a technique to apply it: pass dependencies in (usually through the
  constructor) instead of creating them inside.
- **Inversion of Control** is the broader idea that a framework or container, not your code, decides when
  and how objects are created and wired together.

## In practice

SOLID principles are guidelines, not laws. Apply them when they make the code easier to change, and don't
create five interfaces for a 50-line script (see [KISS](./03-kiss.md) and [YAGNI](./04-yagni.md)).

They work best alongside:

- **Continuous refactoring**: improve the design a little every time you touch the code.
- **Design patterns**: many patterns are ready-made applications of SOLID. See
  [Design Patterns](../03-design-patterns.md).
- **Automated tests**: they let you refactor without fear. TDD in particular tends to push code toward
  SOLID designs naturally.
