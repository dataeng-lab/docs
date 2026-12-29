---
title: DAO (Data Access Object)
---

# DAO (Data Access Object)

A **DAO (Data Access Object)** is a class whose only job is to talk to a data source (a database, a file, an
external API). It hides *how* data is read and written behind simple methods like `find_by_id()` or
`save()`, so the rest of the application never deals with SQL, connections or file formats.

:::tip Think of a DAO as
The single door between your application and the database. Everything that goes in or out passes through it.
:::

## Why use a DAO

- **Separation of concerns**: business logic stays free of SQL and connection handling. Each side can evolve
  without knowing the details of the other.
- **Testability**: in unit tests, you replace the real DAO with a fake one that keeps data in memory. No
  database is needed.
- **Maintainability**: all queries for one entity live in one place. When a table changes, you know exactly
  where to look.
- **Flexibility**: switching from PostgreSQL to another store means writing a new DAO implementation. The
  business code doesn't change.

## Example

Start with an interface that describes *what* the application needs, then provide one or more
implementations that describe *how*.

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass

# Domain model
@dataclass
class User:
    id: int
    name: str

# DAO interface: what operations are available
class UserDAO(ABC):
    @abstractmethod
    def find_by_id(self, user_id: int) -> User | None: ...

    @abstractmethod
    def save(self, user: User) -> None: ...

# Real implementation: all the SQL lives here
class PostgresUserDAO(UserDAO):
    def __init__(self, connection) -> None:
        self.conn = connection

    def find_by_id(self, user_id: int) -> User | None:
        with self.conn.cursor() as cur:
            cur.execute("SELECT id, name FROM users WHERE id = %s", (user_id,))
            row = cur.fetchone()
        return User(*row) if row else None

    def save(self, user: User) -> None:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (id, name) VALUES (%s, %s) "
                "ON CONFLICT (id) DO UPDATE SET name = EXCLUDED.name",
                (user.id, user.name),
            )
        self.conn.commit()

# Fake implementation for tests
class InMemoryUserDAO(UserDAO):
    def __init__(self) -> None:
        self.users: dict[int, User] = {}

    def find_by_id(self, user_id: int) -> User | None:
        return self.users.get(user_id)

    def save(self, user: User) -> None:
        self.users[user.id] = user
```

The service that uses it only knows about the interface. The concrete DAO is injected from outside:

```python
class UserService:
    def __init__(self, user_dao: UserDAO) -> None:
        self.user_dao = user_dao

    def rename(self, user_id: int, new_name: str) -> None:
        user = self.user_dao.find_by_id(user_id)
        if user is None:
            raise ValueError(f"User {user_id} not found")
        user.name = new_name
        self.user_dao.save(user)

# In production:  UserService(PostgresUserDAO(connection))
# In tests:       UserService(InMemoryUserDAO())
```

## Best practices

- **Define an interface** (an abstract class or a `Protocol`) so implementations can be swapped.
- **Keep DAOs focused on CRUD** (Create, Read, Update, Delete) for one entity or table.
- **Keep business rules out.** Validation, calculations and decisions belong in the service layer. A DAO
  that decides things becomes hard to reuse.
- **Use parameterized queries** (`%s` placeholders, never string formatting) to prevent SQL injection.
- **Inject DAOs** through the constructor rather than creating them inside services. See
  [Dependency Inversion](../01-principles/01-solid.md).

## Related patterns

- **Repository**: similar goal, but at a higher level. A repository works with domain objects as if they were
  an in-memory collection (`orders.add(order)`), while a DAO stays closer to the tables. The repository is a
  key pattern in Domain-Driven Design, and a repository often uses one or more DAOs internally.
- **DTO (Data Transfer Object)**: often used alongside DAOs to move data between layers without exposing
  internal models. See [DTO](./03-dto.md).
