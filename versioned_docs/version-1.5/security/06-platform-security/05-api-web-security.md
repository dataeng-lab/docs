---
title: Data API & Web Security
---

# Data API & Web Security

Data teams increasingly expose data through **APIs** (data products, feature serving, reverse ETL endpoints) and
**web UIs** (BI portals, Airflow, Superset, internal apps built with Streamlit or Dash). These are classic web
attack surfaces.

## Securing data APIs

Follow the [OWASP API Security Top 10](https://owasp.org/API-Security/). The most relevant points for data APIs:

| Risk | Mitigation |
|---|---|
| **Broken object-level authorization (BOLA)** | Check that the caller may access *this* customer, tenant, or dataset on every request, not just that they are logged in |
| **Broken authentication** | OAuth2/OIDC with validated JWTs (see [OAuth 2.0 & OIDC](../02-identity-access/04-oauth2-oidc.md)). No API keys in URLs |
| **Excessive data exposure** | Return only the needed fields. Never `SELECT *` straight to JSON. Apply the same masking rules as the warehouse |
| **Unrestricted resource consumption** | Pagination with maximum page sizes, query timeouts, rate limiting and quotas per client |
| **Injection** | Parameterised queries only. Allowlist sortable/filterable columns. Never interpolate user input into SQL |
| **Security misconfiguration** | TLS only, CORS restricted to known origins, verbose errors and stack traces off in production |

### Parameterised queries

```python
# ❌ SQL injection: country = "FR' OR '1'='1"
cur.execute(f"SELECT * FROM orders WHERE country = '{country}'")

# ✅ Parameterised
cur.execute("SELECT id, amount FROM orders WHERE country = %s", (country,))
```

Dynamic identifiers (table or column names chosen by the user) cannot be parameterised. Validate them against an
allowlist, or use your driver's identifier quoting (for example `psycopg.sql.Identifier`).

The same applies to **text-to-SQL / LLM-generated queries**: run them with a read-only role restricted to the
allowed schemas, with row limits and timeouts. Treat the generated SQL as untrusted input.

## HTTP security headers

Security headers tell the browser to enable protections. They are **client-side controls**: the browser has to
implement them, and silently ignores headers it does not recognise. They complement server-side security and do
not replace it.

| Header | Protects against | Example value |
|---|---|---|
| `Strict-Transport-Security` (HSTS) | Downgrade to HTTP, insufficient transport security | `max-age=31536000; includeSubDomains` |
| `Content-Security-Policy` (CSP) | Cross-site scripting (XSS), data injection | `default-src 'self'; frame-ancestors 'none'` |
| `X-Frame-Options` / CSP `frame-ancestors` | Clickjacking (your UI embedded in a malicious page) | `DENY` |
| `X-Content-Type-Options` | MIME sniffing | `nosniff` |
| `Referrer-Policy` | Leaking URLs (which may contain IDs) to third parties | `strict-origin-when-cross-origin` |
| `Permissions-Policy` | Unneeded browser features (camera, geolocation) | `camera=(), geolocation=()` |
| `Cache-Control` | Sensitive responses stored in shared caches | `no-store` for personal data |

Check a site with [securityheaders.com](https://securityheaders.com) or Mozilla Observatory.

## Securing data web UIs

- Put Airflow, Superset, Grafana, Spark/Flink UIs, Jupyter, and Kafka UIs behind **SSO** (OIDC), or an
  authenticating proxy (oauth2-proxy, an identity-aware proxy). Never expose them to the internet without
  authentication.
- Use role-based permissions inside the tool: Airflow `Viewer` vs `Op` vs `Admin`, Superset dataset-level access.
- Rotate the application secret keys (Airflow `[webserver] secret_key`, Superset `SECRET_KEY`). Leaked keys allow
  session forgery.
- Remember that **Jupyter / notebook servers are remote code execution by design**: authenticate them and isolate
  them per user.
- Internal apps (Streamlit, Dash, Gradio): authenticate users, and make the app query data *as the user*, or apply
  row/column filters, rather than through one all-powerful service account.

## Webhooks and inbound integrations

- Verify **signatures** on incoming webhooks (HMAC with a shared secret, for example Stripe or GitHub) and reject
  stale timestamps to prevent replay.
- Validate payloads against a schema before writing them to the lake.
