---
title: Encryption Fundamentals
---

# Encryption Fundamentals

## Three building blocks

| | Purpose | Reversible? | Algorithms to use | Avoid |
|---|---|---|---|---|
| **Symmetric encryption** | Confidentiality of bulk data | Yes, with the same key | AES-256-GCM, ChaCha20-Poly1305 | DES, 3DES, RC4, AES-ECB |
| **Asymmetric encryption** | Key exchange, signatures, identity | Yes, with the other key of the pair | RSA ≥ 2048 (3072 preferred), ECDSA/Ed25519, ECDH/X25519 | RSA-1024 |
| **Hashing** | Integrity, fingerprints, deduplication | No | SHA-256, SHA-3, BLAKE2/3 | MD5, SHA-1 (for security uses) |

### Symmetric encryption

One secret key both encrypts and decrypts. It is fast, which makes it suitable for terabytes of data: disk
encryption, S3 server-side encryption, Parquet encryption. The hard part is **distributing and protecting the
key**.

- **AES** (Advanced Encryption Standard) uses key sizes of **128, 192 or 256 bits**.
- Use an **authenticated mode** (GCM) so that tampering is detected. Never use ECB: identical plaintext blocks
  give identical ciphertext.
- Never reuse a nonce/IV with the same key in GCM.

### Asymmetric (public-key) encryption

Each party has a key pair: a **public key**, which can be shared, and a **private key**, which stays secret.

- **Encryption**: encrypt with the recipient's *public* key. Only their *private* key can decrypt.
- **Signature**: sign with your *private* key. Anyone can verify with your *public* key. This proves origin and
  integrity, and is used for JWTs, certificates, and signed artifacts.
- It is slow, so in practice it is used to exchange or wrap a **symmetric key**, which then encrypts the data.
  This is what TLS and envelope encryption do.

### Hashing

A hash function maps any input to a fixed-size **fingerprint** (SHA-256 gives 256 bits). It is one-way, and a
tiny change in the input changes the output completely.

- Verify file integrity after transfer (`sha256sum file.parquet`).
- **Do not hash passwords with plain SHA**. Use a slow, salted password hash: **Argon2id, bcrypt, scrypt**.
- **Hashing PII is not anonymisation.** An email or phone number hashed without a secret can be reversed by
  hashing every candidate value. To pseudonymise identifiers, use a **keyed hash (HMAC-SHA256)** with a secret key
  stored in a KMS, or use tokenization.

```python
import hmac, hashlib
pseudo_id = hmac.new(secret_key, email.lower().encode(), hashlib.sha256).hexdigest()
```

## Envelope encryption

How cloud KMSs and most data platforms encrypt large volumes:

```
             ┌─────────────── KMS / HSM ────────────────┐
             │  KEK (Key Encryption Key) never leaves   │
             └───────────────┬──────────────────────────┘
                             │ encrypts / decrypts
                             ▼
   DEK (Data Encryption Key) ──encrypts──► data (file, block, column)
   stored *encrypted* next to the data
```

1. Generate a random **DEK** for each object, file, or partition.
2. Encrypt the data locally with the DEK (AES-GCM).
3. Ask the KMS to encrypt (wrap) the DEK with the **KEK**. Store the wrapped DEK alongside the data.
4. To read, ask the KMS to unwrap the DEK. This call is **authorised and logged**.

Benefits: the KEK never leaves the HSM, bulk encryption is local and fast, rotating the KEK does not require
re-encrypting the data, and revoking access to the KEK makes all data under it unreadable (**crypto-shredding**).

## Encryption in transit vs. at rest vs. in use

| State | Threat | Control |
|---|---|---|
| **In transit** | Network sniffing, man-in-the-middle | TLS 1.2+/1.3, mTLS, SSH/SFTP, VPN |
| **At rest** | Stolen disks, snapshots, backups, misconfigured buckets | Disk/volume encryption, SSE-KMS, TDE, file/column-level encryption |
| **In use** | Memory dumps, a compromised host, the cloud operator | Confidential computing (Nitro Enclaves, SGX, AMD SEV), homomorphic encryption (niche) |

Encryption at rest with platform-managed keys protects against physical theft, but **not** against someone with
valid credentials. Combine it with access control, column-level protection, and customer-managed keys. See
[Encryption at Rest](../04-data-protection/02-encryption-at-rest.md).
