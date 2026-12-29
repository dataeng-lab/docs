---
title: Architectural Design
---

# Architectural Design

**Architecture** is the high-level structure of a software system: which big pieces exist, what each one is
responsible for, how they talk to each other, and how data flows between them.

Design principles and patterns work at the level of classes and functions. Architecture works one level up,
on decisions that are **expensive to change later**: how the system is split into services, where data is
stored, how the components communicate, and how everything is deployed.

## What a good architecture aims for

- **Maintainability**: you can change one part without understanding or breaking the rest.
- **Scalability**: the system can handle more data or more users by adding resources.
- **Testability**: business logic can be tested without real databases, networks or cloud services.
- **Modularity**: components have clear boundaries and can be replaced independently.
- **Performance and reliability**: the system is fast enough and keeps working when something fails.

These goals often conflict. Microservices improve independent deployment but add network calls and
operational overhead. Architecture is mostly about choosing the trade-offs that fit your context.

## Common architectural styles

| Style | Idea | Good fit when |
|---|---|---|
| **Monolith** | One deployable application containing all features. | A small team or a new product. It is simple to build, test and deploy. |
| **Microservices** | Many small services, each owning one business capability and its own data, talking over the network. | Several teams need to deploy independently, and parts of the system scale differently. |
| **Layered (n-tier)** | Code organized in layers: presentation → business logic → data access. Each layer only calls the one below. | Classic business applications. It is easy to understand. |
| **Event-driven** | Components communicate by publishing and reacting to events (often through Kafka or a message queue). | Real-time pipelines and loosely coupled systems that must react to changes. |
| **Hexagonal, Onion, Clean** | Business logic sits at the center and doesn't depend on frameworks, databases or UIs. Those are plugged in through interfaces. | Long-lived systems with complex business rules, where infrastructure is likely to change. |

## Building blocks

Whatever the style, an architecture is assembled from the same kinds of components: databases and data
lakes, message queues and event streams, APIs, batch and streaming jobs, caches, and user-facing frontends.

## In this section

- [Clean Architecture](./01-clean-architecture.md): keep business logic independent of infrastructure, and
  separate commands from queries.
- [DAO (Data Access Object)](./02-dao.md): isolate all data access code behind a dedicated interface.
- [DTO (Data Transfer Object)](./03-dto.md): carry data between layers and systems without exposing internal
  models.
