---
title: Concurrency and Multi-threading
---

# Concurrency and Multi-threading

Most programs do one thing at a time. **Concurrency** is about structuring a program so that it can make
progress on **several tasks during the same period**, for example downloading ten files at once instead of
one after the other.

Two terms are often mixed up:

- **Concurrency**: several tasks are *in progress* at the same time. They may take turns on a single CPU core.
- **Parallelism**: several tasks are *executing* at the exact same instant, on different CPU cores.

A single cook preparing three dishes by switching between them is concurrency. Three cooks each preparing
one dish is parallelism.

## Processes and threads

| | Process | Thread |
|---|---|---|
| **What it is** | A running program, with its own memory space | A unit of execution *inside* a process |
| **Memory** | Isolated from other processes | Shared with the other threads of the same process |
| **Cost to create** | High (heavyweight) | Low (lightweight) |
| **Communication** | Through pipes, queues, sockets or files | Directly, through shared variables |
| **If it crashes** | Other processes keep running | It can take down the whole process |

Every program starts with one process and one **main thread**. It can then start more threads to run tasks
concurrently.

On the JVM (Java, Scala, Spark), threads fall into two groups:

- **System (daemon) threads**, started by the JVM itself, such as the garbage collector. They don't keep the
  application alive.
- **User threads**, created by the developer. In practice, they are usually managed through a thread pool
  such as Java's `ExecutorService`, rather than created by hand.

## I/O-bound vs CPU-bound work

Choosing the right tool depends on what your tasks spend their time doing.

- **I/O-bound** tasks mostly *wait*: for a network response, a database query, a file read. Threads or async
  code work well, because while one task waits, another can run.
- **CPU-bound** tasks mostly *compute*: parsing, compressing, number crunching. They need real parallelism on
  several cores.

### The special case of Python

In CPython (the standard Python interpreter), the **GIL (Global Interpreter Lock)** allows only one thread
to execute Python code at a time. Threads still help for I/O-bound work, because the GIL is released while
waiting on I/O. But they do **not** speed up CPU-bound Python code.

| Workload | Use in Python |
|---|---|
| I/O-bound, a moderate number of tasks | `threading` or `concurrent.futures.ThreadPoolExecutor` |
| I/O-bound, thousands of tasks | `asyncio` |
| CPU-bound | `multiprocessing` or `concurrent.futures.ProcessPoolExecutor` |
| Large-scale data | A distributed engine such as Spark, which parallelizes across machines for you |

:::note
Python 3.13 introduced an experimental "free-threaded" build without the GIL. It is not the default yet, so
the advice above still applies to most environments.
:::

## Thread pools

Creating a thread for every task is wasteful and can exhaust the system. A **thread pool** keeps a fixed
number of worker threads and feeds them tasks from a queue.

```python
from concurrent.futures import ThreadPoolExecutor
import requests

urls = [f"https://api.example.com/items/{i}" for i in range(100)]

def fetch(url: str) -> int:
    return requests.get(url, timeout=10).status_code

with ThreadPoolExecutor(max_workers=10) as pool:
    statuses = list(pool.map(fetch, urls))
```

Here, 10 threads download 100 URLs. That is roughly 10 times faster than a simple loop, because each thread
spends most of its time waiting on the network. Switching to `ProcessPoolExecutor` gives the same API for
CPU-bound work.

## What can go wrong

Because threads share memory, they can interfere with each other.

### Race condition

A **race condition** happens when the result depends on the unpredictable order in which threads run.

```python
import threading

counter = 0

def increment() -> None:
    global counter
    for _ in range(100_000):
        counter += 1   # read, add, write: three steps that can interleave

threads = [threading.Thread(target=increment) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()

print(counter)  # expected 400000, but may be less
```

Two threads can both read `counter = 5`, both add 1, and both write `6`. One increment is lost.

### Fix: synchronization with a lock

A **lock** (or mutex) ensures that only one thread at a time runs a critical section of code.

```python
lock = threading.Lock()

def increment() -> None:
    global counter
    for _ in range(100_000):
        with lock:
            counter += 1
```

Locks make code correct but slower, because threads now wait for each other. Keep critical sections as short
as possible.

### Deadlock

A **deadlock** happens when two or more threads each hold a lock and wait for a lock held by another. None
of them can continue, and the program freezes.

```text
Thread A: holds lock 1, waits for lock 2
Thread B: holds lock 2, waits for lock 1
```

How to avoid it:

- **Always acquire locks in the same order** everywhere in the code.
- **Use timeouts** when acquiring locks (`lock.acquire(timeout=5)`).
- **Hold as few locks as possible**, ideally one at a time.

### Visibility and `volatile` (JVM)

On the JVM, each thread may keep a cached copy of a variable for speed, so one thread might never see
another thread's update. Declaring a field `volatile` in Java tells the JVM to:

- **never cache** the variable in a thread-local copy, and
- **always read and write it from main memory**, so every thread sees the latest value.

`volatile` guarantees visibility, **not atomicity**: `count++` on a volatile field is still a race condition.
For that, use `synchronized` blocks or atomic classes like `AtomicInteger`.

## Safer ways to share work

The best way to avoid synchronization bugs is to share as little mutable state as possible:

- **Use immutable data.** If nothing can change, there's nothing to protect. See
  [Functional Programming](./05-functional-programming.md).
- **Communicate through queues** instead of shared variables. In the **producer/consumer** pattern, some
  threads put work on a thread-safe queue (`queue.Queue` in Python) and others take it off.
- **Prefer high-level tools** (`concurrent.futures`, `asyncio`, Spark) over raw threads and locks. They solve
  the hard parts for you.
