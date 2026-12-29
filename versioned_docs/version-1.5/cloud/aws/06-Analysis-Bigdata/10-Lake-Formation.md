# Lake Formation

Lake Formation manages access to a data lake built on S3 and the Glue Data Catalog. Instead of writing S3 bucket policies and IAM policies per path, you grant permissions on databases, tables, columns and rows, much like a database, and every integrated engine enforces them.

## A data lake on AWS

```text
S3 (raw, curated, analytics zones)
  + Glue Data Catalog (table definitions)
  + Lake Formation (permissions)
  -> Athena, EMR, Glue, Redshift Spectrum, QuickSight
```

Lake Formation doesn't store data or run queries. It sits on top of the Catalog and decides who can see what.

## How permissions work

1. **Register** an S3 location with Lake Formation. Lake Formation then hands out temporary credentials to read that location on behalf of authorized users, so users no longer need direct S3 access.
2. **Grant** permissions to IAM users and roles, IAM Identity Center users, or external accounts:
   - on databases and tables (`SELECT`, `INSERT`, `ALTER`, `DROP`, ...),
   - on specific columns (include or exclude lists),
   - on rows and cells, through **data filters** (a row filter expression plus a column list).
3. Engines like Athena, EMR, Glue and Redshift Spectrum ask Lake Formation for credentials and filter the results.

### LF-tags

At scale, grant by tag instead of by table. Attach tags like `domain=sales` or `classification=pii` to databases, tables or columns, then grant on tag expressions (e.g. analysts can `SELECT` where `classification=public`). New tables get the right access as soon as they're tagged.

### Hybrid access mode

Lets Lake Formation permissions and existing IAM and S3 policies coexist on the same tables, so you can move users over gradually instead of all at once.

## Cross-account sharing

- Share databases or tables with other accounts or with the whole organization. It uses AWS RAM under the hood.
- The consumer account creates a resource link in its own Catalog and grants access locally.
- This is the usual building block for a data mesh: each domain owns its account and shares data products.

## Other features

- **Blueprints:** templates to ingest data from databases or logs into the lake (they generate Glue workflows).
- **Audit:** data access is logged in CloudTrail.
- Works with Iceberg, Hudi and Delta tables registered in the Catalog.

## Gotchas

- An IAM principal also needs IAM permissions on Lake Formation and Glue APIs. Lake Formation grants alone are not enough.
- Turning Lake Formation on for existing tables can break jobs that relied on IAM-only access. Use hybrid access mode, or check the default `IAMAllowedPrincipals` grants, before switching.
- Not every engine or feature enforces fine-grained (row and cell) filters. Check the engine's documentation before relying on them.
