# Encryption

1. Encryption in flight (SSL)
   - Data encrypted before sending, decrypted by the receiving server
   - Protects against MITM (Man-in-the-Middle) attacks
   - SSL certificates secure HTTPS

2. Server side encryption at rest
   - Server encrypts data after receiving it and decrypts it before sending it
   - Stored encrypted with a key (usually a data key)

3. Client side encryption
   - Client encrypts the data; the server **never** decrypts it

- SSE-S3
- SSE-KMS
- SSE-C
- Client Side Encryption
- Encryption in transit (SSL)
