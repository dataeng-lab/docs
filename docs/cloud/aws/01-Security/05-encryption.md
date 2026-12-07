# Encryption

1. Encryption in flight (SSL)
   - Data encrypted before sending and decrypted when received by the server
   - To protect against the MITM (Man-in-the-Middle) attack
   - SSL certificates help to secure HTTPS

2. Server side encryption at rest
   - Data is encrypted after being received by the server
   - Data decrypted before being sent
   - It is stored in an encrypted form thanks to a key (usually a data key)

3. Client side encryption
   - Data encrypted by the client and **never** decrypted by the server

- SSE-S3
- SSE-KMS
- SSE-C
- Client Side Encryption
- Encryption in transit (SSL)
