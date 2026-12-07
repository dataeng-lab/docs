---
title: DRY
---

# DRY: Don't Repeat Yourself

> Every piece of knowledge must have a single, unambiguous, authoritative representation within a system.
>
> — Andy Hunt and Dave Thomas, *The Pragmatic Programmer*

DRY is often summarized as "don't copy-paste code", but the original idea is broader: **each piece of
knowledge (a business rule, a configuration value, a schema) should be defined in exactly one place.** If it
is written down in two places, sooner or later someone will update one and forget the other.

## Why it matters

- **Fewer bugs**: a fix applied in one place fixes the problem everywhere.
- **Easier changes**: when a rule changes, you edit one function, not ten files.
- **Better readability**: a well-named function says *what* happens, instead of repeating *how* each time.

## Example

**Violation:** the same cleaning rule is copied into two jobs.

```python
# job_orders.py
orders["email"] = orders["email"].str.strip().str.lower()

# job_customers.py
customers["email"] = customers["email"].str.strip().str.lower()
```

If the rule changes (say, you also need to remove `+tags` from addresses), you must find and update every
copy. Miss one, and the two tables no longer join correctly.

**Applied:** the rule lives in one function that both jobs import.

```python
# cleaning.py
def normalize_email(series):
    return series.str.strip().str.lower()

# job_orders.py
orders["email"] = normalize_email(orders["email"])

# job_customers.py
customers["email"] = normalize_email(customers["email"])
```

## DRY beyond code

Duplication also hides outside functions:

- **Configuration**: the same bucket name or connection string hard-coded in several scripts. Put it in one
  config file or environment variable.
- **Schemas**: a table schema defined in SQL DDL, again in a Spark `StructType`, and again in documentation.
  Generate the others from one source of truth when you can.
- **Documentation**: comments that restate what the code already says drift out of date. Let the code speak
  and document the *why*.

## Don't overdo it

:::warning DRY is not over-abstraction
Two pieces of code that *look* the same are not necessarily the same *knowledge*. If they exist for
different reasons, they will evolve differently, and forcing them into one shared function creates a tangle
of flags and parameters.
:::

A useful rule of thumb is the **rule of three**: the first time, just write it. The second time, notice the
duplication. The third time, extract it. Waiting a little lets you see what the common part really is before
you abstract it. A small amount of duplication is cheaper than the wrong abstraction.
