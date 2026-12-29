---
title: Code Smells
---

# Code Smells

A **code smell** is a surface sign that something may be wrong with the design. The code still works, so a
smell is not a bug. But it makes the code harder to understand and change, and it often hides bugs to come.
The term was popularized by Martin Fowler's book *Refactoring*.

Recognizing a smell gives you a name for the problem and usually points to a known fix (a **refactoring**).

## Duplicated code

**What it looks like:** the same or very similar logic in several places.

**Why it hurts:** a fix or a change has to be applied everywhere, and one copy is always forgotten.

**Fix:** extract the shared logic into a function or class and call it from each place. See
[DRY](../01-principles/02-dry.md).

## Long method

**What it looks like:** a function that scrolls off the screen and does several things in sequence.

**Why it hurts:** hard to understand, hard to test, and hard to reuse any single part of it.

**Fix:** extract each step into a well-named function. Often the comments that separate blocks inside the
method are good names for those new functions.

## Large class (God class)

**What it looks like:** a class with many attributes, many methods and dependencies on many other classes.
It "knows" too much and does too much. It usually grows that way because no clear design was set up early,
so new code kept being added to the most convenient place.

**Why it hurts:** every change touches it, so it becomes a bottleneck and a source of merge conflicts.

**Fix:** divide and conquer. Find groups of attributes and methods that belong together and extract them into
their own classes. See the [Single Responsibility Principle](../01-principles/01-solid.md).

## Long parameter list

**What it looks like:** a function that takes six, eight or more arguments.

**Why it hurts:** calls are hard to read, arguments are easy to swap by mistake, and every new parameter
changes every caller.

**Fixes:**

- If several parameters come from the same object, pass the object itself.
- If some parameters always travel together (like `start_date` and `end_date`), group them in a small class
  or dataclass, for example `DateRange`.

## Feature envy

**What it looks like:** a method that uses the data and methods of *another* class more than its own.

```python
class InvoicePrinter:
    def total(self, order) -> float:
        return sum(line.price * line.quantity for line in order.lines) - order.discount
```

**Why it hurts:** the logic lives far from the data it works on, so changes to `Order` ripple into
`InvoicePrinter`.

**Fix:** move the method (or the part that envies the other class) to where the data lives.

```python
class Order:
    def total(self) -> float:
        return sum(line.price * line.quantity for line in self.lines) - self.discount
```

## High cyclomatic complexity

**What it looks like:** many nested `if`, `elif`, loops and `try` blocks in one function. **Cyclomatic
complexity** counts the number of independent paths through the code. Each branch adds one.

**Why it hurts:** each path needs its own test, and humans can't keep many paths in their head at once.

**Fixes:**

- Use early returns (guard clauses) instead of deep nesting.
- Extract branches into separate functions.
- Replace long type-based conditionals with polymorphism or a lookup table (a dictionary of functions).

Tools like **Radon** or **Ruff** for Python can measure complexity and flag functions above a threshold.

## Other common smells

- **Magic numbers**: unexplained literals like `if status == 3`. Use named constants or enums.
- **Dead code**: functions, variables or branches that are never used. Delete them.
- **Primitive obsession**: using raw strings and numbers for domain concepts (an email, an amount of money)
  instead of small dedicated types that can validate themselves.
- **Shotgun surgery**: one logical change forces small edits in many different classes. This is the opposite
  of a God class, and the fix is to bring the scattered pieces together.
