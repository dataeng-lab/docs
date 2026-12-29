---
title: TLS & PKI
---

# TLS & PKI

**TLS (Transport Layer Security)** encrypts and authenticates network connections. It replaced **SSL (Secure
Sockets Layer)**, which is fully deprecated, although people still say "SSL". TLS protects HTTPS, and also JDBC
connections, Kafka, LDAPS, SMTP, and Spark RPC.

TLS provides:

- **Confidentiality**: traffic is encrypted.
- **Integrity**: tampering is detected.
- **Authentication**: the server proves its identity with a certificate. With **mTLS**, the client does too.

Use **TLS 1.2 or 1.3** only. Disable SSLv3, TLS 1.0 and TLS 1.1.

## The handshake

![TLS handshake](../img/https-handshake.png)

TLS combines both kinds of cryptography:

1. **Asymmetric** cryptography authenticates the server (certificate + signature) and agrees on a shared secret
   (ECDHE key exchange). This solves the problem of exchanging symmetric keys.
2. **Symmetric** cryptography (AES-GCM / ChaCha20) then encrypts the session, because it is fast.

Simplified TLS 1.3 handshake:

1. **ClientHello**: supported versions, cipher suites, key share.
2. **ServerHello**: chosen cipher, its key share, **certificate**, and a signature proving it owns the private key.
3. The client **validates the certificate**: chain up to a trusted CA, hostname matches, not expired, not revoked.
4. Both sides derive session keys. Application data flows encrypted.

Certificates are what prevent **man-in-the-middle** attacks. Without validating them, the encryption still
works, but you may be encrypting traffic to the attacker.

## Public Key Infrastructure (PKI)

PKI answers the question "does this public key really belong to `kafka-1.example.com`?"

- **CA (Certificate Authority)**: a trusted entity that signs certificates. **Root CAs** are pre-installed in
  operating systems and JVMs. **Intermediate CAs** sign end-entity certificates. Internal platforms usually run a
  **private CA** (AWS Private CA, HashiCorp Vault PKI, cert-manager, Active Directory CS).
- **CSR (Certificate Signing Request)**: generated with your key pair. It contains your public key and identity.
  The CA validates it and signs.
- **Certificate (X.509)**: a file that contains:
  - the subject's **public key**,
  - the subject (CN) and **Subject Alternative Names (SAN)**: the DNS names or IPs it is valid for,
  - the issuer, the validity period, key usages,
  - the CA's **digital signature**.

  X.509 certificates are encoded with ASN.1, usually stored as **PEM** (base64 text, `-----BEGIN CERTIFICATE-----`)
  or **DER** (binary).
- **Chain of trust**: leaf certificate → intermediate CA → root CA (trusted locally).
- **Revocation**: CRLs and OCSP. Short-lived certificates (days) with automated renewal are increasingly
  preferred to revocation.

```bash
# Generate a key and CSR
openssl req -new -newkey rsa:3072 -nodes -keyout kafka-1.key -out kafka-1.csr \
  -subj "/CN=kafka-1.example.com" -addext "subjectAltName=DNS:kafka-1.example.com"

# Inspect a certificate
openssl x509 -in kafka-1.crt -noout -text

# Check what a server presents
openssl s_client -connect kafka-1.example.com:9093 -showcerts
```

## Mutual TLS (mTLS)

With mTLS, the client **also** presents a certificate, so both sides are authenticated. It is common for
service-to-service traffic: Kafka clients and brokers, service meshes (Istio, Linkerd), database clients. The
client certificate's subject becomes the identity used for authorization, for example a Kafka ACL on
`User:CN=orders-producer`.

## Keystores and truststores (Java/JVM tools)

Kafka, Spark, Trino, Flink, and most JDBC drivers run on the JVM and use:

- **Keystore**: *my* private key and certificate (what I present).
- **Truststore**: the CA certificates *I trust* (how I validate the other side).

```bash
# Create a truststore containing the internal CA
keytool -importcert -alias internal-ca -file ca.crt -keystore truststore.jks -storepass "$TS_PASS" -noprompt

# Bundle a key + cert into a PKCS12 keystore
openssl pkcs12 -export -in client.crt -inkey client.key -certfile ca.crt \
  -name client -out client.p12 -passout env:KS_PASS
```

Prefer PKCS12 over the legacy JKS format.

## Database connections

Always require TLS **and certificate verification** for databases:

| Database | Connection setting |
|---|---|
| PostgreSQL | `sslmode=verify-full sslrootcert=ca.pem` (`require` encrypts but does **not** verify the server) |
| MySQL | `ssl-mode=VERIFY_IDENTITY` |
| SQL Server | `encrypt=true;trustServerCertificate=false` |
| Snowflake / BigQuery / Databricks | TLS by default. Keep certificate validation enabled in drivers |

## Common mistakes

- Disabling verification to "make it work" (`verify=False`, `trustServerCertificate=true`,
  `ssl.endpoint.identification.algorithm=`). This defeats the purpose of TLS.
- Certificates expiring in production. Automate renewal (cert-manager, ACME, Vault PKI) and monitor expiry dates.
- Wildcard certificates shared across many systems. If one is compromised, all of them are exposed.
- Private keys committed to Git or baked into container images.

## Further reading

- [Mozilla SSL Configuration Generator](https://ssl-config.mozilla.org/)
- [Kafka security: encryption with SSL](https://kafka.apache.org/documentation/#security_ssl)
