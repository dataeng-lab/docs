---
title: Schema Registry
---

# Schema Registry

Kafka itself only sees bytes. It doesn't know or check what is inside a record. That is flexible, but
dangerous: if a producer renames a field or changes a type, every consumer may break at once.

A **Schema Registry** (Confluent's is the most widely used; Apicurio and AWS Glue Schema Registry are
alternatives) solves this. It is a separate service that:

- **stores schemas** (Avro, Protobuf or JSON Schema) with a version history,
- **checks compatibility** before a new schema version is accepted,
- lets records carry a small **schema ID** instead of the full schema.

## How it works

1. A producer serializes a record with a schema. On the **first** write with that schema, the serializer
   registers it (or looks it up) and receives an ID.
2. Each record contains a magic byte, the 4-byte schema ID, then the encoded data.
3. A consumer reads the ID, fetches that schema **once**, caches it and decodes the record.

Both sides cache schemas, so the registry is not called for every message.

## Subjects

Schemas are grouped into **subjects**. Each subject has a list of versions and its own compatibility rule.
With the default naming strategy, the subject is the topic name plus `-key` or `-value`: the value schema of
topic `orders` lives in subject `orders-value`.

## Compatibility modes

The compatibility mode decides which changes the registry accepts. The terms are about **who can read
whose data**:

| Mode | Rule | Allowed changes (Avro) | Upgrade order |
|---|---|---|---|
| **BACKWARD** (default) | Consumers on the new schema can read data written with the previous one | Delete fields, add fields **with defaults** | Consumers first |
| **FORWARD** | Consumers on the previous schema can read data written with the new one | Add fields, delete fields **with defaults** | Producers first |
| **FULL** | Both backward and forward | Add or delete fields **with defaults** only | Any order |
| **NONE** | No checks | Anything | Coordinate everything by hand |

The `_TRANSITIVE` variants (`BACKWARD_TRANSITIVE`, `FORWARD_TRANSITIVE`, `FULL_TRANSITIVE`) check the new
schema against **all** previous versions, not only the latest. Use them when consumers may read old data, for
example when replaying a topic from the beginning.

Practical rule: **always give new fields a default value**. That keeps most changes compatible in every
mode. For the Avro format itself, see [Avro](../03-file-formats/02-avro.md).

## Example

```json
{
  "type": "record",
  "name": "Order",
  "fields": [
    {"name": "id", "type": "string"},
    {"name": "amount", "type": "double"},
    {"name": "currency", "type": "string", "default": "EUR"}
  ]
}
```

Adding `currency` with a default is backward compatible: a new consumer reading an old record without
`currency` simply gets `"EUR"`.

## Production settings

Letting clients register schemas automatically is convenient in development. In production, it means any
application can change a topic's contract. Turn it off in producers and register schemas through CI/CD:

```properties
auto.register.schemas=false
use.latest.version=true
```

## REST API

The registry listens on port **8081** by default.

```bash
# All subjects
curl http://localhost:8081/subjects

# Versions of a subject, and one specific version
curl http://localhost:8081/subjects/orders-value/versions
curl http://localhost:8081/subjects/orders-value/versions/latest

# Test a schema against the latest version before registering it
curl -X POST http://localhost:8081/compatibility/subjects/orders-value/versions/latest \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  -d '{"schema": "..."}'

# Read or change the compatibility of a subject
curl http://localhost:8081/config/orders-value
curl -X PUT http://localhost:8081/config/orders-value \
  -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  -d '{"compatibility": "FULL"}'
```
