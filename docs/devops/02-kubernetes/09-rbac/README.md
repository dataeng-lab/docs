---
title: RBAC
---

# Role-Based Access Control (RBAC)

## Identities

Kubernetes knows two kinds of identities:

- **Users** are people or external tools. There's no `User` object: identities come from outside, through OIDC, a
  cloud provider's IAM, or client certificates. Groups come from there too.
- **Service accounts** are for Pods. They're Kubernetes objects in a namespace, and use short-lived tokens that are
  renewed automatically.

For people, use **OIDC** or your cloud's IAM. Avoid static token files, and keep client certificates for emergency
access: they can't be revoked before they expire.

## Roles and bindings

**Role-based access control** links a subject to a set of permissions:

| Object | Scope | Content |
|---|---|---|
| `Role` | A namespace | What can be done: verbs on resources |
| `ClusterRole` | The whole cluster | The same, plus cluster-level resources such as nodes |
| `RoleBinding` | A namespace | Gives a Role, or a ClusterRole, to a subject |
| `ClusterRoleBinding` | The whole cluster | Gives a ClusterRole everywhere |

Permissions only add up. There's no "deny" rule.

```yaml title="rbac.yaml"
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-reader
  namespace: finance
rules:
  - apiGroups: [""]              # "" is the core group: pods, services, configmaps...
    resources: ["pods", "pods/log"]
    verbs: ["get", "list", "watch"]
  - apiGroups: ["apps"]          # deployments, statefulsets, daemonsets...
    resources: ["deployments"]
    verbs: ["get", "list"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: pod-reader
  namespace: finance
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: pod-reader
subjects:
  - kind: Group
    name: finance-analysts
    apiGroup: rbac.authorization.k8s.io
  - kind: ServiceAccount
    name: reporting
    namespace: finance
```

Check the result:

```bash
kubectl auth can-i list pods -n finance --as=system:serviceaccount:finance:reporting
kubectl auth can-i --list -n finance
```

When something is refused, the error says exactly what's missing:

```text
pods is forbidden: User "system:serviceaccount:finance:reporting" cannot list resource "pods"
in API group "" in the namespace "dev"
```

Here, the role exists in `finance` but the application is asking for `dev`. Copy the verb, the resource and the group
from the message into a Role, rather than giving more rights than needed.

### Good habits

- Start from the built-in ClusterRoles (`view`, `edit`, `admin`), bound per namespace.
- Avoid `*` in verbs or resources, and keep `cluster-admin` for a very small group.
- **Creating Pods is a powerful right.** Someone who can create a Pod in a namespace can use any service account
  and read any Secret in it.
- **`list` on Secrets shows their content**, not only their names. Give `get` on named Secrets instead, with
  `resourceNames`.
- Bind roles to groups rather than to people. Someone who changes teams then loses access without any change in the
  cluster.
- Keep roles in Git, and look from time to time at who has everything:

```bash
kubectl get clusterrolebindings -o wide | grep cluster-admin
```

### Service accounts for applications

Give each application its own service account, and don't mount a token if it doesn't call the Kubernetes API:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: api
  namespace: dev
automountServiceAccountToken: false
```

If the application does call the Kubernetes API, as Airflow does to create Pods, leave the token on and give the service
account a Role with only the verbs it uses:

```yaml title="airflow-role.yaml"
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: pod-launcher
  namespace: airflow
rules:
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["create", "get", "list", "watch", "patch", "delete"]
  - apiGroups: [""]
    resources: ["pods/log", "events"]
    verbs: ["get", "list"]
```

On a managed cluster, link the service account to a cloud role (EKS Pod Identity, Workload Identity on GKE and
AKS). Pods then reach S3 or BigQuery without any stored key.

On a test cluster without OIDC, you can give someone access with a
[client certificate](../tools/scripts/user-certificate.md).
