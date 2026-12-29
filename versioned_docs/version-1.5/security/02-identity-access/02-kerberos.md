---
title: Kerberos
---

# Kerberos

Kerberos is a network authentication protocol based on **tickets** and **symmetric cryptography**. It is the
standard way to secure the Hadoop ecosystem (HDFS, YARN, Hive, HBase), and it is widely used with Kafka, Spark,
Trino, and Active Directory environments.

![Kerberos flow](../img/kerberos.png "kerberos")

## Key concepts

- **Principal**: an identity that Kerberos can authenticate.
  - **User principal**: a person, for example `alice@EXAMPLE.COM`.
  - **Service principal (SPN)**: a service on a host, for example `hdfs/node1.example.com@EXAMPLE.COM`.
- **Realm**: an administrative authentication domain (written in uppercase, for example `EXAMPLE.COM`). Every
  principal belongs to one realm.
- **KDC (Key Distribution Center)**: the trusted third party. It has three parts:
  - **Kerberos database**: principals, their secret keys, ticket lifetime policies, expiration dates.
  - **Authentication Server (AS)**: authenticates the client and issues a **TGT (Ticket Granting Ticket)**.
  - **Ticket Granting Server (TGS)**: validates the TGT and issues **service tickets** for specific services.
- **Keytab**: a file that holds a principal's long-term keys. Services and batch jobs use it to authenticate
  without a password. **A keytab is as sensitive as a password**: protect it with file permissions, store it in a
  secrets manager, and never commit it.
- **Credential cache**: where `kinit` stores the TGT and service tickets on the client (see `klist`).

### Principal format

| Type | Format | Example |
|---|---|---|
| User | `primary@REALM` | `bob@EXAMPLE.COM` |
| User with instance | `primary/instance@REALM` | `bob/admin@EXAMPLE.COM` |
| Service | `service/fqdn@REALM` | `hdfs/node1.example.com@EXAMPLE.COM` |

Principals are **case-sensitive**. Service principals depend on correct **DNS forward and reverse resolution**.
Hostname mismatches are the most common cause of Kerberos failures.

## How authentication works

1. The client runs `kinit` and asks the **AS** for a TGT. The request is protected with a key derived from the
   user's password, so the password never travels over the network.
2. The AS returns a **TGT**, encrypted with the KDC's own key, plus a session key.
3. When the client wants to reach a service, such as the HDFS NameNode, it sends the TGT to the **TGS**.
4. The TGS returns a **service ticket** encrypted with the service's key (taken from the service keytab).
5. The client presents the service ticket to the service, which decrypts it with its keytab. If decryption
   works, the client is authenticated. Mutual authentication lets the client verify the service as well.

Tickets have a lifetime (often 10–24 h) and can be renewed up to a maximum renewable lifetime. Long-running
jobs must handle renewal (see below).

### Example: `hdfs dfs -ls`

1. `kinit alice` gets a TGT and stores it in the credential cache.
2. `hdfs dfs -ls /` makes the Hadoop client use the TGT to get a service ticket for
   `nn/namenode.example.com@EXAMPLE.COM`.
3. Hadoop RPC presents the service ticket to the NameNode, which authenticates Alice. Authorization (HDFS
   permissions or Ranger policies) is then checked against `alice`.

## Advantages and limits

- Single sign-on: authenticate once, then reach many services.
- Passwords never travel over the network.
- One central repository of user and service credentials.
- Limits: the KDC is critical (run it highly available), clocks must be synchronised (default skew tolerance is
  5 minutes, so run NTP), and it does not work across the internet or with most SaaS tools. Those use
  OAuth2/OIDC instead.

## Trust between realms

- **One-way trust**: users of realm A can reach services in realm B, but not the other way round. A typical
  setup is a Hadoop MIT KDC realm trusting the corporate Active Directory realm.
- **Two-way (full) trust**: both realms trust each other.

## Kerberos for data engineering tools

### Hadoop cluster setup (overview)

1. Install a KDC, or use Active Directory.
2. Create a service principal for each service on each host (`nn/`, `dn/`, `rm/`, `nm/`, `hive/`, ...).
3. Export keytabs and distribute them to the hosts with strict permissions (`chmod 400`, owned by the service
   user).
4. Set `hadoop.security.authentication=kerberos` and the per-service principal and keytab properties.
5. Map principals to local users with `hadoop.security.auth_to_local` rules.

Cloudera Manager and Ambari automate most of these steps.

### Spark on YARN

Pass a principal and keytab so that Spark can obtain and **renew delegation tokens** for long-running jobs:

```bash
spark-submit \
  --master yarn \
  --principal etl-svc@EXAMPLE.COM \
  --keytab /etc/security/keytabs/etl-svc.keytab \
  my_job.py
```

### Kafka clients (SASL/GSSAPI)

```properties
security.protocol=SASL_SSL
sasl.mechanism=GSSAPI
sasl.kerberos.service.name=kafka
sasl.jaas.config=com.sun.security.auth.module.Krb5LoginModule required \
    useKeyTab=true storeKey=true \
    keyTab="/etc/security/keytabs/producer.keytab" \
    principal="producer@EXAMPLE.COM";
```

### Python (e.g. Hive, Impala, Trino)

Run `kinit -kt service.keytab service@EXAMPLE.COM` before the job (or in a sidecar that refreshes it), then use a
client that supports GSSAPI, such as `requests-kerberos` or `PyHive` with `auth="KERBEROS"`.

## Installing an MIT KDC (lab)

### Server side

```bash
# 1. Install the KDC and admin server
sudo yum install krb5-server krb5-libs krb5-workstation
```

2. Configure the realm in `/etc/krb5.conf` (shared with clients):

```ini
[libdefaults]
  default_realm = EXAMPLE.COM
  dns_lookup_kdc = false
  ticket_lifetime = 24h
  renew_lifetime = 7d

[realms]
  EXAMPLE.COM = {
    kdc = kdc.example.com
    admin_server = kdc.example.com
  }

[domain_realm]
  .example.com = EXAMPLE.COM
```

3. Adjust KDC settings, such as encryption types and lifetimes, in `/var/kerberos/krb5kdc/kdc.conf`. Disable
   weak encryption types (DES, RC4) and keep `aes256-cts-hmac-sha1-96` / `aes256-cts-hmac-sha384-192`.

```bash
# 4. Create the KDC database (-s stores the master key in a stash file)
sudo kdb5_util create -r EXAMPLE.COM -s

# 5. Grant admin rights to */admin principals and create one
echo "*/admin@EXAMPLE.COM *" | sudo tee /var/kerberos/krb5kdc/kadm5.acl
sudo kadmin.local -q "addprinc root/admin"

# 6. Start the services
sudo systemctl enable --now krb5kdc kadmin
```

### Client side and everyday commands

```bash
sudo yum install krb5-workstation krb5-libs   # Debian/Ubuntu: krb5-user

kinit alice                                   # get a TGT (prompts for password)
klist                                         # show cached tickets
kdestroy                                      # remove tickets

# Create a service principal and export its keytab (on the KDC)
kadmin.local -q "addprinc -randkey etl-svc@EXAMPLE.COM"
kadmin.local -q "ktadd -k /tmp/etl-svc.keytab etl-svc@EXAMPLE.COM"

kinit -kt /tmp/etl-svc.keytab etl-svc@EXAMPLE.COM   # authenticate with a keytab
klist -kt /tmp/etl-svc.keytab                       # list keys inside a keytab
```

### Troubleshooting

- `Clock skew too great`: synchronise clocks with NTP/chrony.
- `Server not found in Kerberos database`: wrong hostname or SPN. Check DNS (`hostname -f`, reverse lookup).
- `Pre-authentication failed`: wrong password, or the keytab is outdated because the principal's key was
  changed after export.
- Debug logging: `export KRB5_TRACE=/dev/stdout` (MIT clients) or `-Dsun.security.krb5.debug=true` (Java).

## Further reading

- [MIT Kerberos documentation](https://web.mit.edu/kerberos/krb5-latest/doc/)
- *Hadoop Security*, Ben Spivey & Joey Echeverria (O'Reilly), chapter 4
- [Spark security: Kerberos](https://spark.apache.org/docs/latest/security.html#kerberos)
