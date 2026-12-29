---
title: Kafka Security
---

# Kafka Security

A default Kafka installation has **no authentication, no authorization, and no encryption**. Anyone who can reach
a broker can produce to or consume from any topic. Securing Kafka means configuring all three, plus the
surrounding components (Schema Registry, Connect, ZooKeeper or KRaft controllers).

## Listeners and security protocols

Each listener uses one security protocol:

| Protocol | Encryption | Authentication |
|---|---|---|
| `PLAINTEXT` | ❌ | ❌ |
| `SSL` | ✅ TLS | Optional mTLS (client certificates) |
| `SASL_PLAINTEXT` | ❌ | SASL |
| `SASL_SSL` | ✅ TLS | SASL |

In production, use only `SSL` (with mTLS) or `SASL_SSL`.

```properties
# server.properties (broker)
listeners=INTERNAL://:9093,EXTERNAL://:9094
advertised.listeners=INTERNAL://kafka-1.internal:9093,EXTERNAL://kafka-1.example.com:9094
listener.security.protocol.map=INTERNAL:SSL,EXTERNAL:SASL_SSL
inter.broker.listener.name=INTERNAL

ssl.keystore.location=/etc/kafka/secrets/kafka-1.keystore.p12
ssl.keystore.type=PKCS12
ssl.truststore.location=/etc/kafka/secrets/truststore.p12
ssl.client.auth=required          # mTLS on SSL listeners
```

## Authentication options

| Mechanism | How | When to use |
|---|---|---|
| **mTLS** | Client certificate. Identity = certificate DN | Internal services, with an automated PKI |
| **SASL/SCRAM-SHA-512** | Username + salted password stored in Kafka | Simple setups. Rotate the credentials |
| **SASL/GSSAPI** | Kerberos | Hadoop / Active Directory environments |
| **SASL/OAUTHBEARER** | OAuth2/OIDC tokens | Integration with the corporate IdP, short-lived tokens |
| **SASL/PLAIN** | Username + password | Only over TLS, and with a proper callback (not a static JAAS file) |
| **Cloud IAM** | AWS MSK IAM, Confluent Cloud API keys / OAuth | Managed services |

### Client configuration (SASL/SCRAM over TLS)

```properties
bootstrap.servers=kafka-1.example.com:9094
security.protocol=SASL_SSL
sasl.mechanism=SCRAM-SHA-512
sasl.jaas.config=org.apache.kafka.common.security.scram.ScramLoginModule required \
    username="orders-producer" password="${file:/etc/kafka/secrets/creds.properties:password}";
ssl.truststore.location=/etc/kafka/secrets/truststore.p12
ssl.truststore.type=PKCS12
```

The `${file:...}` syntax relies on a config provider, so secrets stay out of the main config file. Kafka Connect
can also pull from Vault or cloud secret managers.

## Authorization (ACLs)

Enable an authorizer and deny by default:

```properties
authorizer.class.name=org.apache.kafka.metadata.authorizer.StandardAuthorizer   # KRaft
allow.everyone.if.no.acl.found=false
super.users=User:CN=kafka-admin;User:admin
```

Grant per application, on resource **prefixes** that follow your topic naming convention:

```bash
# Producer: write to its own topics
kafka-acls.sh --bootstrap-server kafka:9094 --command-config admin.properties \
  --add --allow-principal User:orders-producer \
  --producer --topic orders. --resource-pattern-type prefixed

# Consumer: read topics + use its consumer group
kafka-acls.sh --bootstrap-server kafka:9094 --command-config admin.properties \
  --add --allow-principal User:orders-analytics \
  --consumer --topic orders. --group orders-analytics --resource-pattern-type prefixed
```

With a topic naming convention such as `domain.dataset.version`, prefixed ACLs keep policies manageable. Larger
setups use Ranger, Confluent RBAC, or GitOps tools (Julie Ops, Terraform providers) to manage ACLs as code.

## Encryption at rest and payload protection

- Brokers store messages unencrypted on disk. Use **encrypted volumes**.
- For sensitive fields, apply **client-side (end-to-end) encryption**: the producer encrypts fields before
  sending (envelope encryption with KMS), so that brokers, operators, and unauthorised consumers only see
  ciphertext. Confluent's client-side field-level encryption (CSFLE) and custom serializers both implement this.
- Alternatively, **tokenise PII before producing** to shared topics.

## Surrounding components

- **ZooKeeper** (legacy): enable SASL and TLS, and set `zookeeper.set.acl=true`. Better: migrate to **KRaft**,
  which removes ZooKeeper.
- **Schema Registry**: require authentication and restrict who can register or change schemas. A malicious schema
  change can break or poison consumers.
- **Kafka Connect**: its REST API can create connectors that read and write anywhere. Protect it with
  authentication, keep it off public networks, and externalise connector secrets with config providers.
- **Admin UIs** (AKHQ, Kafka UI, Conduktor): SSO plus read-only roles for most users. Message browsing exposes
  data.

## Operations

- Set **quotas** (produce/fetch byte rates, request rates) for each client, to contain noisy or malicious
  clients.
- Monitor authentication failures and ACL denials (authorizer logs at `INFO` level).
- Rotate SCRAM credentials and certificates. Automate certificate renewal.
- Keep retention as short as possible for topics with personal data, and use compacted topics with tombstones to
  support deletion (see [Privacy & Compliance](../04-data-protection/04-privacy-compliance.md)).

## Further reading

- [Apache Kafka security documentation](https://kafka.apache.org/documentation/#security)
