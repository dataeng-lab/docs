---
title: YAGNI
---

# YAGNI: You Aren't Gonna Need It

YAGNI comes from Extreme Programming (XP). It says:

> Don't implement something until you actually need it.

It is tempting to add a parameter, a plugin system or a configuration flag "just in case". Most of the time,
that future need never arrives, or it arrives in a different shape than you guessed. Meanwhile, the extra
code still has to be read, tested and maintained.

## Why it matters

Speculative code has real costs, even if nobody uses it:

- **Time to build** it, instead of the feature that's actually needed.
- **Time to maintain** it: every refactoring and every upgrade must keep it working.
- **Extra complexity**: readers have to understand options that serve no purpose.
- **Wrong guesses**: when the real need appears, the speculative design often doesn't fit and has to be
  rewritten anyway.

## Example

**Violation:** support for SMS and retries was added, but the application only ever sends emails.

```python
def send_notification(user: str, method: str = "email", retries: int = 3) -> None:
    for _ in range(retries):
        if method == "email":
            print(f"Sending email to {user}")
            return
        elif method == "sms":
            print(f"Sending SMS to {user}")
            return
```

**Applied:** build only what is used today.

```python
def send_email(user: str) -> None:
    print(f"Sending email to {user}")
```

If SMS becomes a real requirement, you add it then, with the actual requirements in hand. Thanks to the
simpler starting point, that change will also be easier.

## Common violations

- Writing features you think you *might* need later.
- Adding configuration options or flags nobody has asked for.
- Building generic base classes or plugin systems before there is a second use case.
- Supporting several databases or file formats "for flexibility" when only one is used.

## What YAGNI is not

YAGNI is about **features**, not quality. It is not an excuse to skip tests, error handling, logging or a
sensible structure. Clean, well-tested code is exactly what makes it cheap to add a feature later, when you
really need it.

## Summary

Build what you need now, keep it clean, and trust that you can extend it later. YAGNI pairs naturally with
[KISS](./03-kiss.md): one tells you not to build the unnecessary thing, the other tells you to build the
necessary thing simply.
