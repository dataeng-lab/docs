---
title: KISS
---

# KISS: Keep It Simple, Stupid

KISS is a design principle that says **the simplest solution that works is usually the best one**. The
phrase comes from engineering (it is usually attributed to Kelly Johnson, an aircraft engineer at Lockheed) and applies
just as well to software.

Simple code is easier to read, test and debug. Every extra layer, abstraction or clever trick is something
the next person has to understand before they can change anything.

## The core idea

- **Solve the problem in front of you**, not a more general version of it.
- **Prefer clarity over cleverness.** Code is read far more often than it is written.
- **Use the standard tools first.** The built-in function or the well-known library usually beats a
  home-made framework.

## Example

**Overengineered:** wrapping a simple calculation in layers that add nothing.

```python
class AdditionStrategy:
    def execute(self, a: int, b: int) -> int:
        result = a + b
        if result is None:
            raise RuntimeError("Unexpected error")
        return result

class Calculator:
    def __init__(self, strategy: AdditionStrategy) -> None:
        self.strategy = strategy

    def compute(self, a: int, b: int) -> int:
        return self.strategy.execute(a, b)

total = Calculator(AdditionStrategy()).compute(2, 3)
```

**Simple and clear:**

```python
def add(a: int, b: int) -> int:
    return a + b
```

A more realistic data-engineering case: if a few lines of SQL do the job, you probably don't need a custom
Python class hierarchy to generate that SQL.

## Common violations

- Using design patterns where a plain function would do.
- Too many layers of indirection: a call goes through five classes before anything happens.
- One-liners that are clever but take a minute to decode.
- Building a configurable "framework" when you have exactly one use case (see [YAGNI](./04-yagni.md)).

## Simple is not the same as easy

Keeping things simple often takes *more* effort, not less: you have to understand the problem well enough to
remove what is not needed. KISS doesn't mean skipping error handling, tests or validation either. It means
not adding complexity that the problem doesn't require.
