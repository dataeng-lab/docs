---
title: Clean Code
---

# Clean Code

Clean code is code that **someone else can read, understand and change safely**. That someone is often
you, six months later. Code is read far more often than it is written, so making it easy to read pays off
quickly: fewer bugs, faster reviews, and less fear of touching things.

This page covers the habits that matter most day to day. When code starts to feel wrong, the
[Code Smells](./01-code-smells.md) page helps you put a name on the problem.

## Naming

Good names are the cheapest documentation you can write.

- **Reveal intent.** A name should say what something is or does, so you don't need a comment.
  `days_since_last_login` is better than `d` or `tmp`.
- **Avoid misleading names.** Don't call something `user_list` if it's a dictionary, or `get_data()` if it
  also deletes files.
- **Make names pronounceable and searchable.** `customer_id` is easy to say in a meeting and easy to grep.
  `cstmrIdx2` is neither.
- **Be consistent.** Pick one word per concept (`fetch`, `get` or `load`) and stick to it across the codebase.
- **Match the scope.** A loop index can be `i`. A module-level constant deserves a full, descriptive name.

## Functions

- **Keep them small** and focused on one task. If you need "and" to describe what a function does, split it.
- **Use few parameters.** Beyond three or four, group related values into an object (a dataclass, for example).
- **Avoid hidden side effects.** A function called `validate_order()` should not also write to the database.
- **Stay at one level of abstraction.** Don't mix high-level steps ("load, clean, save") with low-level
  details (string parsing) in the same function.

## Comments

- **Explain *why*, not *what*.** The code shows what it does. A comment is useful for the reason behind a
  non-obvious choice: a workaround, a business rule, a performance trade-off.
- **Delete commented-out code.** Version control remembers it for you.
- **Keep comments up to date.** A wrong comment is worse than no comment.

## Error handling

- **Use exceptions rather than return codes.** An exception can't be silently ignored the way a `-1` return
  value can.
- **Catch only what you can handle.** A bare `except:` that swallows everything hides real bugs.
- **Give context.** An error message should say what failed and why: `"Failed to load orders from
  s3://bucket/2024-01-01: file not found"` beats `"Error"`.
- **Define custom exceptions** for your domain (`SchemaMismatchError`, `MissingPartitionError`) so callers can
  react to specific failures.
- **Wrap third-party APIs** behind your own small interface. This reduces coupling to a vendor's design,
  makes it easy to swap libraries, and lets you mock them in tests.
- **Don't return `None` for "nothing found" when a collection is expected.** Return an empty list instead,
  or make the absence explicit with `Optional` types.
- **Don't pass `None` around** as a meaningful value. Use defaults or explicit optional parameters.

## Unit tests

Tests are what make refactoring safe, and clean code depends on regular refactoring.

- **Automate them** and run them on every change (locally and in CI).
- **Test behavior, not implementation**, so that tests don't break every time you restructure the code.
- **Cover edge cases**: empty input, nulls, duplicates, very large values, time zones.
- **Keep tests independent.** Each test sets up its own data and can run alone, in any order.
- **Use descriptive names** like `test_returns_zero_when_no_orders`, so a failing test tells you what broke.
- **Treat test code like production code.** Keep it readable and refactor it too.

## Formatting

Let tools handle style, so reviews can focus on logic. In Python, a formatter like **Black** or **Ruff**
plus a linter in CI removes all debates about spaces and line length.

:::tip
Clean code is not about style for its own sake. It is about building software that stays reliable and easy
to change as it grows.
:::
