---
title: DTO (Data Transfer Object)
---

# DTO (Data Transfer Object)

A **DTO (Data Transfer Object)** is a simple object whose only purpose is to **carry data** from one part of
a system to another. It has fields, and little or no behavior.

DTOs typically sit at the boundaries of an application:

- between a client and a server (the JSON body of an API request or response),
- between an API layer and the business layer,
- between two services exchanging messages (for example, events on a Kafka topic).

:::tip Think of a DTO as
A suitcase: it packs exactly what needs to travel, in a format both sides agree on, and nothing else.
:::

## Why not just send the domain model?

Your internal domain models (see [Clean Architecture](./01-clean-architecture.md)) contain business logic
and often more data than the outside world should see. Exposing them directly causes three problems:

- **Leaks**: internal fields like a password hash or an internal status end up in an API response.
- **Coupling**: every internal refactoring (renaming a field, splitting a class) breaks external clients.
- **Over-fetching**: you send far more data than the receiver needs.

A DTO acts as a contract. The domain model can change freely, as long as the mapping to the DTO stays the
same.

## Example

```python
from dataclasses import dataclass
from datetime import datetime

# Domain model: internal, with business logic and sensitive fields
@dataclass
class User:
    id: int
    name: str
    email: str
    password_hash: str
    created_at: datetime

    def can_log_in(self) -> bool: ...

# Input DTO: what a client sends to create a user
@dataclass(frozen=True)
class CreateUserRequest:
    name: str
    email: str
    password: str

# Output DTO: what the API returns. No password hash, no internal logic.
@dataclass(frozen=True)
class UserResponse:
    id: int
    name: str
    email: str

    @staticmethod
    def from_domain(user: User) -> "UserResponse":
        return UserResponse(id=user.id, name=user.name, email=user.email)
```

A service converts DTOs to domain objects on the way in, and domain objects to DTOs on the way out:

```python
class UserService:
    def __init__(self, user_dao) -> None:
        self.user_dao = user_dao

    def create(self, request: CreateUserRequest) -> UserResponse:
        user = User(
            id=self.user_dao.next_id(),
            name=request.name,
            email=request.email.lower(),
            password_hash=hash_password(request.password),
            created_at=datetime.now(),
        )
        self.user_dao.save(user)
        return UserResponse.from_domain(user)
```

In practice, Python libraries like **Pydantic** are often used for DTOs because they also validate types and
parse JSON. FastAPI, for example, uses Pydantic models as request and response DTOs.

## Benefits

- **Encapsulation**: internal models stay hidden from external consumers.
- **Security**: only the fields you explicitly choose are exposed.
- **Decoupling**: the internal design and the external contract can evolve separately.
- **Performance**: you send only the data the receiver needs.
- **Validation at the boundary**: input is checked once, as it enters the system.

## Best practices

- **Keep DTOs simple.** Fields and, at most, validation or formatting. No business logic.
- **Make them immutable** (`frozen=True` dataclasses or frozen Pydantic models): data in transit shouldn't
  change.
- **Map explicitly** between DTOs and domain models. Automatic "copy all fields" mapping is exactly how
  sensitive fields leak.
- **Version them** when they are part of a public API or an event schema, so old clients keep working.
- **Generate them from a specification** (OpenAPI, Avro, Protobuf) when several services share them.

## DTO vs DAO

The two names look alike but solve different problems:

| | DTO | [DAO](./02-dao.md) |
|---|---|---|
| **Is** | A data container | A class that performs data access |
| **Responsible for** | Carrying data between layers or systems | Reading and writing data in a storage |
| **Contains** | Fields | Methods like `find_by_id()`, `save()` |

They often work together: a DAO loads a domain object from the database, and a DTO built from it is sent to
the client.
