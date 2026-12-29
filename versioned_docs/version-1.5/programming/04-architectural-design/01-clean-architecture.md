---
title: Clean Architecture
---

# Clean Architecture

**Clean Architecture** is an approach described by Robert C. Martin. Its goal is to keep the most valuable
part of your system, the **business rules**, independent of everything that is likely to change: frameworks,
databases, user interfaces and external services.

It belongs to the same family as **Hexagonal Architecture** (Ports and Adapters) and **Onion Architecture**.
They use different names but share the same central idea.

## The layers

The system is drawn as concentric circles. From the inside out:

1. **Entities**: core business objects and rules (an `Order`, a `Customer`, how a discount is calculated).
   They would be the same whatever technology you used.
2. **Use cases**: application-specific actions that orchestrate entities ("place an order", "compute the
   daily revenue report").
3. **Interface adapters**: code that converts data between the use cases and the outside world: controllers,
   presenters, [DAOs](./02-dao.md) and repository implementations, [DTOs](./03-dto.md).
4. **Frameworks and drivers**: the outer details, such as the web framework, the database, Spark, cloud SDKs
   and message brokers.

## The dependency rule

> Source code dependencies must point **only inward**.

Inner layers know nothing about outer layers. An entity never imports a database library, and a use case
never calls a web framework directly.

When a use case needs something from the outside (for example, to save an order), it defines an
**interface** for it, and an outer layer provides the implementation. This is the
[Dependency Inversion Principle](../01-principles/01-solid.md) applied at the scale of the whole system.

```python
from typing import Protocol

# Inner layer: the use case defines what it needs
class OrderRepository(Protocol):
    def save(self, order: "Order") -> None: ...

class PlaceOrder:
    def __init__(self, repository: OrderRepository) -> None:
        self.repository = repository

    def execute(self, order: "Order") -> None:
        order.validate()          # business rule
        self.repository.save(order)

# Outer layer: a concrete implementation plugged in from outside
class PostgresOrderRepository:
    def save(self, order: "Order") -> None:
        ...  # SQL goes here, and only here
```

## Why it's worth it

- **Testable**: use cases can be tested with an in-memory repository, without a database.
- **Independent of frameworks**: you can upgrade or replace a framework without rewriting business rules.
- **Independent of storage**: moving from PostgreSQL to a data lake only touches the outer layer.
- **Easier to understand**: the use cases describe what the system does, in business terms.

The cost is more interfaces and more files. For a small script or a short-lived job, that cost is rarely
justified. For a long-lived system with real business logic, it usually is.

## Command-Query Separation (CQS)

A related principle that keeps methods predictable is **Command-Query Separation**, introduced by Bertrand
Meyer. Every method should be **either** a command **or** a query, never both.

| | Command | Query |
|---|---|---|
| **Purpose** | Does something | Answers a question |
| **Changes state?** | Yes | No |
| **Returns a value?** | No | Yes |
| **Example** | `account.deposit(100)` | `account.balance()` |

The benefit is that you can call a query as many times as you like, in any order, without fear: asking a
question never changes the answer. When a method both modifies state and returns a value, readers can't tell
from the call site whether it is safe to call twice.

```python
class Account:
    def deposit(self, amount: float) -> None:   # command
        self._balance += amount

    def balance(self) -> float:                 # query
        return self._balance
```

:::note
There are pragmatic exceptions. `stack.pop()` both removes and returns an element, and that is fine. CQS is
a guideline that makes code easier to reason about, not an absolute rule.
:::

At the architecture level, the same idea scales up into **CQRS** (Command Query Responsibility Segregation):
separate models, and sometimes separate databases, for writing and for reading. It is common in
event-driven systems, where the write side produces events and the read side builds views optimized for
queries.
