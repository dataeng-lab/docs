---
title: Functional Programming
---

# Functional Programming

**Functional programming (FP)** is a way of writing programs by combining **functions that take data in and
return new data out**, without changing anything along the way. Instead of a sequence of steps that modify
variables, a program becomes a pipeline of transformations.

This matters a lot in data engineering, often without people noticing. A Spark job is functional at heart:
DataFrames are immutable, and `select`, `filter` and `groupBy` each return a *new* DataFrame instead of
modifying the old one. That is what allows Spark to split the work across many machines and to recompute a
lost partition safely.

You don't need a "functional language" to benefit from FP. Python, Scala, Java and JavaScript all support
the core ideas.

## Core principles

### Pure functions

A function is **pure** when:

1. **It is deterministic**: the same inputs always give the same output.
2. **It has no side effects**: it doesn't change anything outside itself.

```python
# Pure: depends only on its inputs, changes nothing
def add_vat(price: float, rate: float) -> float:
    return price * (1 + rate)
```

```python
# Impure: reads and modifies global state, and prints
total = 0

def add_to_total(amount: float) -> float:
    global total
    total += amount   # modifies state outside the function
    print(total)      # I/O
    return total
```

Calling `add_vat(100, 0.2)` always returns `120.0`, whatever happened before. Calling `add_to_total(10)`
returns a different result depending on how many times it was called already, which makes it much harder to
test and to reason about.

### Immutability

Data is **never modified in place**. To "change" something, you create a new value with the change applied.

```python
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class User:
    user_id: int
    email: str

user = User(1, "Alice@Example.com")
clean_user = replace(user, email=user.email.lower())  # new object, original untouched
```

Immutability removes a whole class of bugs: no other part of the program can change your data behind your
back. It also makes sharing data between threads safe, because nothing can be modified concurrently.

### Higher-order functions

A **higher-order function** takes a function as an argument or returns one. They let you separate *what* to
do with each element from *how* to iterate.

```python
from functools import reduce

amounts = [120, 45, 300, 80]

large = list(filter(lambda a: a > 100, amounts))        # [120, 300]
with_vat = list(map(lambda a: a * 1.2, amounts))         # [144.0, 54.0, 360.0, 96.0]
total = reduce(lambda acc, a: acc + a, amounts, 0)       # 545
```

In Python, list comprehensions are usually more readable than `map` and `filter` with lambdas, and they are
just as functional:

```python
large = [a for a in amounts if a > 100]
with_vat = [a * 1.2 for a in amounts]
total = sum(amounts)
```

Decorators are another common higher-order function in Python: they take a function and return an enhanced
version of it.

### Function composition

Small functions can be **composed** into bigger ones, the way Unix commands are chained with pipes.

```python
from functools import reduce

def pipeline(*steps):
    """Apply each step in order: pipeline(f, g)(x) == g(f(x))."""
    return lambda data: reduce(lambda acc, step: step(acc), steps, data)

clean_email = pipeline(str.strip, str.lower)
clean_email("  Alice@Example.COM ")   # "alice@example.com"
```

### Referential transparency

An expression is **referentially transparent** if you can replace it with its value without changing the
program's behavior. `add_vat(100, 0.2)` can be replaced by `120.0` anywhere. `add_to_total(10)` cannot. This
property comes for free with pure functions, and it is what makes caching (memoization), parallel execution
and lazy evaluation safe.

## Handling side effects

Real programs must read files, call APIs and write to databases. FP doesn't forbid side effects. It
**isolates** them.

The usual structure is often called **"functional core, imperative shell"**:

- A **pure core** contains all the business logic and transformations. It is easy to test.
- A **thin shell** around it does the I/O: read the input, call the core, write the output.

```python
# Pure core: easy to test with plain data
def compute_daily_revenue(orders: list[dict]) -> dict[str, float]:
    revenue: dict[str, float] = {}
    for order in orders:
        revenue[order["date"]] = revenue.get(order["date"], 0) + order["amount"]
    return revenue

# Imperative shell: all side effects live here
def main() -> None:
    orders = read_orders_from_s3("s3://bucket/orders/")   # input
    revenue = compute_daily_revenue(orders)               # pure logic
    write_to_warehouse(revenue)                           # output
```

The loop inside `compute_daily_revenue` modifies a local dictionary, but nothing outside the function can see
it, so from the caller's point of view the function is still pure. That kind of local mutation is a perfectly
reasonable trade-off in Python.

## Benefits

- **Easier testing**: pure functions need no mocks or setup. Give them input, check the output.
- **Safer concurrency**: without shared mutable state, there are no race conditions to worry about.
- **Easier reasoning**: each function can be understood on its own, without knowing the program's history.
- **Reusability**: small, focused functions combine in many ways.

## Trade-offs

- **Learning curve**: some FP concepts and vocabulary (monads, currying, functors) are unfamiliar to many
  teams. You can get most of the benefits without them.
- **Performance**: creating new objects instead of modifying existing ones can cost memory and time for very
  large data. Measure before optimizing.
- **Language fit**: Python has no tail-call optimization, so deep recursion fails. Prefer loops or
  comprehensions over recursion there.

## Useful Python tools

- **Built-ins**: `map`, `filter`, `sorted`, `any`, `all`, `sum`, comprehensions and generators.
- **Standard library**: `functools` (`reduce`, `partial`, `lru_cache`), `itertools`, `operator`.
- **Immutable types**: `tuple`, `frozenset`, frozen dataclasses, `types.MappingProxyType`.
- **Libraries**: `toolz` for composition helpers, and `returns` for `Maybe` and `Result` types that handle
  errors without exceptions.
- **Testing**: `hypothesis` for property-based tests, which check that an invariant holds for many generated
  inputs. It works especially well on pure functions.

## Moving existing code toward FP

1. Find the computations in your code and extract them into functions that take data and return data.
2. Replace in-place mutations of shared data with functions that return new values.
3. Push I/O (files, databases, APIs, logging) to the edges of the program.
4. Add unit tests for the pure functions first. They are the easiest to test and the most valuable.
