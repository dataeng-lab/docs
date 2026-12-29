---
title: Security
---

# Kafka Security

By default, a Kafka cluster is wide open: no encryption, no authentication, no access control. Anyone who can
reach a broker can read and write any topic. Securing Kafka covers three questions:

| Question | Feature |
|---|---|
| Can someone on the network read the data? | **Encryption** with TLS (often still called SSL) |
| Who is this client? | **Authentication** with TLS client certificates or SASL |
| What is this client allowed to do? | **Authorization** with ACLs |

## Listeners and security protocols

A broker accepts connections on one or more **listeners**. Each listener uses one security protocol:

| Protocol | Encryption | Authentication | Use |
|---|---|---|---|
| `PLAINTEXT` | No | No | Local development only |
| `SSL` | Yes | Optional, with client certificates (mTLS) | Production |
| `SASL_PLAINTEXT` | No | Yes, but credentials travel unencrypted | Avoid, except on fully trusted networks |
| `SASL_SSL` | Yes | Yes | Production (most common) |

A typical broker configuration uses separate listeners for clients and for internal traffic:

```properties
listeners=CLIENT://0.0.0.0:9093,INTERNAL://0.0.0.0:9094,CONTROLLER://0.0.0.0:9095
advertised.listeners=CLIENT://broker1.example.com:9093,INTERNAL://broker1.internal:9094
listener.security.protocol.map=CLIENT:SASL_SSL,INTERNAL:SSL,CONTROLLER:SSL
inter.broker.listener.name=INTERNAL
controller.listener.names=CONTROLLER
```

`advertised.listeners` is the address the broker gives to clients. If it is wrong, clients connect to the
bootstrap server successfully and then fail when they try to reach the partition leaders.

You can also set `security.inter.broker.protocol=SSL` instead of `inter.broker.listener.name`, but not both.

## Encryption with TLS

TLS encrypts traffic between clients and brokers, and between brokers. Each broker needs a **keystore** (its
private key and certificate). Clients need a **truststore** (the certificate authority that signed the brokers'
certificates).

```properties
# broker
ssl.keystore.location=/etc/kafka/ssl/broker.keystore.p12
ssl.keystore.password=...
ssl.truststore.location=/etc/kafka/ssl/truststore.p12
ssl.truststore.password=...

# client
security.protocol=SSL
ssl.truststore.location=/etc/kafka/ssl/truststore.p12
ssl.truststore.password=...
```

Encryption costs some CPU, and brokers can no longer use zero-copy for encrypted connections. On modern
hardware, this is rarely a reason to skip it.

## Authentication

### Mutual TLS (mTLS)

With `ssl.client.auth=required` on the broker, each client must present its own certificate. The broker
checks it against its truststore, and the certificate's distinguished name becomes the client's identity
(the **principal**), such as `User:CN=billing-service`.

### SASL

**SASL** (Simple Authentication and Security Layer) is a framework that supports several mechanisms:

| Mechanism | How it works | Notes |
|---|---|---|
| `PLAIN` | Username and password | Only safe over TLS (`SASL_SSL`). Credentials are checked against a static file unless you plug in your own handler. |
| `SCRAM-SHA-256` / `SCRAM-SHA-512` | Salted challenge-response. The password is never sent. | Users are managed in Kafka with `kafka-configs.sh`. |
| `GSSAPI` | Kerberos | Common in Hadoop and enterprise environments. |
| `OAUTHBEARER` | OAuth 2.0 / OIDC tokens | Integrates with identity providers. |

Broker side:

```properties
sasl.enabled.mechanisms=SCRAM-SHA-512
sasl.mechanism.inter.broker.protocol=SCRAM-SHA-512
```

Client side:

```properties
security.protocol=SASL_SSL
sasl.mechanism=SCRAM-SHA-512
sasl.jaas.config=org.apache.kafka.common.security.scram.ScramLoginModule required \
  username="billing-service" password="...";
```

Credentials can also be passed through a JAAS file with
`-Djava.security.auth.login.config=/path/to/kafka_jaas.conf` in `KAFKA_OPTS`, but setting
`sasl.jaas.config` per client is simpler.

## Authorization with ACLs

Once a client is authenticated, **ACLs** (access control lists) decide what it may do. An ACL reads like a
sentence:

> **Principal** P is **Allowed/Denied** **Operation** O **from Host** H on **Resource** R matching
> **ResourcePattern** RP.

For example: `User:billing-service` is **allowed** to **READ** from **any host** on **topic** `orders`.

- **Resources**: `Topic`, `Group`, `Cluster`, `TransactionalId`, `DelegationToken`.
- **Operations**: `Read`, `Write`, `Create`, `Delete`, `Alter`, `Describe`, `IdempotentWrite`, `All`, ...
- **Pattern types**: `LITERAL` (exact name) or `PREFIXED` (every name starting with a prefix, such as
  `billing-`).

Enable the authorizer on brokers (KRaft mode):

```properties
authorizer.class.name=org.apache.kafka.metadata.authorizer.StandardAuthorizer
super.users=User:admin
allow.everyone.if.no.acl.found=false
```

With `allow.everyone.if.no.acl.found=false`, a resource without any ACL is accessible **only to super users**.
This is the safe default: everything is denied unless explicitly allowed.

ACLs are stored in the KRaft metadata log and replicated to all brokers, so a change takes effect within
moments across the cluster. (With ZooKeeper, they were stored in ZooKeeper.) They can be managed with
`kafka-acls.sh` or programmatically through the `Admin` API.

```bash
# Let a consumer read a topic with its group
kafka-acls.sh --bootstrap-server broker1:9093 --command-config admin.properties \
  --add --allow-principal User:billing-service \
  --consumer --topic orders --group billing-service

# Let a producer write, including idempotent writes
kafka-acls.sh --bootstrap-server broker1:9093 --command-config admin.properties \
  --add --allow-principal User:order-service --producer --topic orders

# Transactional producers also need access to their transactional.id
kafka-acls.sh --bootstrap-server broker1:9093 --command-config admin.properties \
  --add --allow-principal User:order-service --producer --topic orders \
  --transactional-id order-service-tx

# List ACLs
kafka-acls.sh --bootstrap-server broker1:9093 --command-config admin.properties --list
```

The `--producer` and `--consumer` shortcuts add the set of ACLs each role needs (for example, a consumer needs
`Read` on the topic **and** on the group).

## Checklist

- Use `SASL_SSL` or `SSL` with client certificates. Never expose `PLAINTEXT` outside a laptop.
- Give every application its own principal, so you can audit and revoke access per application.
- Deny by default and grant the minimum: read on the topics a service consumes, write on the ones it
  produces.
- Protect the internal topics used by Connect, Streams and ksqlDB, as well as Schema Registry.
- Keep secrets out of plain config files where you can, using a config provider or secret manager.
