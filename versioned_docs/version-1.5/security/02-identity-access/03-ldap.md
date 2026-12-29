---
title: LDAP
---

# LDAP

**LDAP (Lightweight Directory Access Protocol)** is a protocol for reading and writing a **directory**: a
hierarchical database of users, groups, hosts, and other objects. The directory is optimised for frequent reads
and rare writes. **Active Directory**, **OpenLDAP**, and **FreeIPA** are common implementations.

In data platforms, LDAP is mainly used to:

- authenticate users of Hive/Impala, Trino, Kafka, Airflow, Superset, Ranger, and others (LDAP "bind"),
- **synchronise groups** so that authorization policies (Ranger, Hadoop group mapping, Trino rules) use corporate
  groups,
- serve as the identity source behind Kerberos (Active Directory provides both).

## Directory structure

Entries form a tree, the **DIT (Directory Information Tree)**. Each entry has a unique **DN (Distinguished
Name)**, built from the attributes on the path to the root:

```
dc=example,dc=com
├── ou=people
│   ├── uid=alice      → dn: uid=alice,ou=people,dc=example,dc=com
│   └── uid=bob
├── ou=groups
│   └── cn=data-engineers
└── ou=services
    └── uid=airflow-svc
```

| Attribute | Meaning |
|---|---|
| `dc` | Domain Component (`dc=example,dc=com` for example.com) |
| `ou` | Organizational Unit (a container) |
| `cn` | Common Name |
| `sn` | Surname |
| `uid` | User ID (OpenLDAP). Active Directory uses `sAMAccountName` / `userPrincipalName` |
| `dn` | Distinguished Name, the full unique path of an entry |
| `memberOf` / `member` | Group membership |

Every entry has one or more **objectClass** values (`inetOrgPerson`, `groupOfNames`, ...) that define the allowed
attributes.

## Ports

- **389**: LDAP (plain text, or upgraded with **StartTLS**)
- **636**: LDAPS (LDAP over TLS)
- **3268 / 3269**: Active Directory Global Catalog (plain / TLS)

:::warning
A simple bind sends the password in clear text. Always use **LDAPS or StartTLS**, and validate the server
certificate.
:::

## Operations

- **Bind**: authenticate. A *simple bind* uses a DN and password. A *SASL bind* can use Kerberos/GSSAPI.
- **Search**: base DN + scope (`base`, `one`, `sub`) + filter.
- **Add / Modify / Delete**: write operations.

```bash
# Find a user and their groups
ldapsearch -H ldaps://ldap.example.com -D "uid=svc-reader,ou=services,dc=example,dc=com" -W \
  -b "dc=example,dc=com" "(uid=alice)" cn mail memberOf

# Members of a group
ldapsearch -H ldaps://ldap.example.com -D "uid=svc-reader,ou=services,dc=example,dc=com" -W \
  -b "ou=groups,dc=example,dc=com" "(cn=data-engineers)" member
```

Filters use prefix notation: `(&(objectClass=person)(memberOf=cn=data-engineers,ou=groups,dc=example,dc=com))`.

## Good practices

- Use a dedicated, **read-only bind account** for each application, and keep its password in a secrets manager.
- Restrict the search base to the OUs the application needs.
- Escape user input in filters to prevent **LDAP injection** (for example, a username of `*)(uid=*`).
- Cache group lookups (Hadoop `hadoop.security.group.mapping.ldap.*`, Ranger usersync) instead of querying on
  every request, but keep the cache short enough that removing someone takes effect quickly.
- Prefer SSO (SAML/OIDC) for web UIs. Use LDAP mainly for group synchronisation and legacy JDBC/ODBC logins.
