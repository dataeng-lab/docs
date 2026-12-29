# IAM

Identity and Access Management decides **who** can do **what** on **which** resource. You grant roles to principals on a resource, and the grant flows down the resource hierarchy. Getting IAM right matters more than any other security setting in Google Cloud.

## How a grant works

- An **allow policy** is attached to a resource (organization, folder, project, or a specific resource such as a bucket or dataset).
- It contains **bindings**: one role plus a list of principals, optionally with a condition.
- Policies are **inherited**: a role granted on a folder applies to every project and resource under it. The effective permissions on a resource are the union of its own policy and all its ancestors'.
- **Deny policies** are separate and take precedence over allow policies. Use them for guardrails such as "nobody outside the security group can delete projects".

## Principals

| Principal | Typical use |
|---|---|
| Google account | A person (`alice@example.com`) |
| Google group | A team. Grant roles to groups, not to individuals |
| Service account | A workload: VM, Cloud Run service, pipeline |
| Google Workspace or Cloud Identity domain | Everyone in your company domain |
| Workforce identity federation | Users from an external IdP (Entra ID, Okta) without Google accounts |
| Workload identity federation | Workloads outside Google Cloud (AWS, Azure, GitHub Actions, on-prem) |
| `allUsers` / `allAuthenticatedUsers` | Public access. Avoid except for genuinely public content |

## Roles

A role is a collection of permissions such as `storage.objects.get`. Three kinds:

- **Basic roles:** Owner, Editor, Viewer. They are very broad (Editor can change almost everything in a project). Avoid them in production. (Billing Account Administrator is a predefined role, not a basic one.)
- **Predefined roles:** maintained by Google for each service, for example `roles/bigquery.dataViewer` or `roles/storage.objectAdmin`. Use these first.
- **Custom roles:** your own list of permissions, defined at **project or organization level**, not on folders. Use them when no predefined role is narrow enough. You have to maintain them as services add permissions.

## IAM Conditions

Add a condition to a binding to limit when it applies: by resource name prefix, resource tag, request time or date. Example: give contractors access only until a given date, or only to buckets whose name starts with `team-a-`.

## Service accounts

- **User-managed service accounts:** you create them, one per workload, with only the roles that workload needs.
- **Default service accounts:** some services create one (for example the Compute Engine default service account), historically with the Editor role. Don't run workloads with them; create dedicated accounts instead.
- **Service agents:** Google-managed accounts that services use to act in your project (for example the Dataflow service agent). Don't remove their roles.
- **Avoid service account keys.** A downloaded JSON key is a long-lived secret that leaks easily. Instead:
  - attach the service account to the resource (VM, Cloud Run, Cloud Functions, Dataflow);
  - use **impersonation** (`--impersonate-service-account`) for humans and CI that need to act as a service account;
  - use **Workload Identity Federation** for workloads outside Google Cloud;
  - use **Workload Identity Federation for GKE** so Kubernetes service accounts map to IAM.
- Block key creation organization-wide with the `iam.disableServiceAccountKeyCreation` organization policy.

## Identity sources

- **Cloud Identity** (free or Premium) or **Google Workspace** provide the users and groups. Cloud Identity is the option when you don't use Gmail and Docs.
- Sync users from Active Directory or Entra ID and sign in through SAML or OIDC SSO, so passwords stay in your IdP.
- Or skip Google accounts entirely with **workforce identity federation**.

## Tools

- **Policy Troubleshooter:** explains why a principal has or doesn't have a permission.
- **IAM Recommender** (role recommendations): suggests removing permissions unused for 90 days.
- **Policy Analyzer:** answers "who can access this resource?".
- **Cloud Audit Logs:** record who changed IAM policies. See [Observability](../08-Operations-Governance/00-observability.md).

## Good practice

- Grant roles to **groups**, at the **lowest level** that works (dataset rather than project, project rather than folder).
- Prefer predefined roles over basic roles; prefer narrow roles over broad ones.
- One service account per workload; no keys.
- Separate projects per environment so IAM boundaries follow environments.
- Review grants regularly with the recommender, and remove access when people change teams.
