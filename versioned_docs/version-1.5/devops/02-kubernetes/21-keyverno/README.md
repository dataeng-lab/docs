---
title: Kyverno
---

# Kyverno

**Kyverno** is a policy engine. It checks objects before they're saved in the cluster, so you can enforce your own rules.
[RBAC](../09-rbac/README.md) can say "this team may create Pods". Kyverno can say "but only with a `team` label, and only
from our registry".

## Install

```bash
helm repo add kyverno https://kyverno.github.io/kyverno/
helm repo update
helm install kyverno kyverno/kyverno --namespace kyverno --create-namespace
```

Every change in the cluster goes through it. If it's down, new Pods may be refused, so run three replicas in production
(`admissionController.replicas=3`).

## A first policy

Policies are Kubernetes objects. This one refuses Pods without a `team` label:

```yaml title="require-team-label.yaml"
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: require-team-label
spec:
  validationActions: ["Deny"]      # start with "Audit" to only report
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: ["v1"]
        operations: ["CREATE", "UPDATE"]
        resources: ["pods"]
  validations:
    - message: "The label 'team' is required."
      expression: "'team' in object.metadata.?labels.orValue([])"
```

The `expression` is written in CEL, the language that Kubernetes also uses for [CRDs](../11-crd/README.md). Try it:

```bash
kubectl run test --image=nginx:1.27 -n dev                         # refused
kubectl run test --image=nginx:1.27 -n dev --labels=team=data      # accepted
```

:::note
Older examples use `kind: ClusterPolicy`, which has been deprecated since Kyverno 1.17. The Kyverno site has a
[migration guide](https://kyverno.io/docs/guides/migration-to-cel/).
:::

## Actions

| Action | Example |
|---|---|
| **Validate** | Refuse Pods without a `team` label |
| **Mutate** | Add a default security context |
| **Generate** | Create a network policy in each new namespace |
| **Clean up** | Delete old test objects on a schedule |
| **Verify images** | Accept only signed images |

## Introduce a policy without breaking things

A new rule in `Deny` can block an urgent deployment, or stop Pods from being replaced after a node failure. So go step by
step:

1. **Start with `Audit`.** Nothing is refused.
2. **Read the reports:** `kubectl get policyreports -A`. They also cover the objects that already exist.
3. **Fix** the manifests, or add an exception for the ones you don't control, such as system namespaces.
4. **Switch to `Deny`.**

Test the policies in CI too, with the `kyverno` command-line tool. Developers then see the problem in their pull request
rather than during the deployment.

## Do you need it?

Kubernetes already has part of this built in:

- [Pod Security Admission](../10-security/README.md#enforce-it-for-everyone) covers the usual rules on privileges,
- `ValidatingAdmissionPolicy` validates objects with CEL, without installing anything.

Add Kyverno when you also need to change or generate objects, verify signatures, or get reports on what already runs.
