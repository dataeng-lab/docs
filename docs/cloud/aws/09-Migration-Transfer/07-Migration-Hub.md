# Migration Hub

Migration Hub was the single place to see the progress of a migration across tools. It pulled status from [MGN](./03-Application-Migration-Service.md) and [DMS](./02-Database-Migration-Service.md) and grouped servers into applications. It also used [Application Discovery Service](./08-Application-Discovery-Service.md) data to plan waves and recommend EC2 sizes.

:::note
Migration Hub has been in maintenance since **November 7, 2025**. New customers can't onboard. Existing customers can keep using it, but AWS won't add features. For new migrations, AWS points customers to its newer migration tooling (AWS Transform).
:::

## What it does

- Tracks the status of each server and application through the migration.
- Strategy Recommendations: suggests a migration path (rehost, replatform, refactor) from discovery data.
- Orchestrator: templates for common migration workflows (e.g. SAP, SQL Server rehost).

It used to integrate with Server Migration Service, which is discontinued. MGN replaced it.

See [Choosing a migration approach](./09-choosing.md) for the 7 Rs and which tool fits each.
