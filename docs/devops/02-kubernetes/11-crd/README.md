---
title: Custom Resources
---

# Custom Resource Definitions

Kubernetes can be extended with your own object types. That's how cert-manager adds `Certificate`, and Argo CD adds
`Application`. You've probably used custom resources without noticing.

- A **CustomResourceDefinition (CRD)** declares a new type and its schema.
- A **custom resource** is one object of that type.

Once the CRD exists, the API server stores, validates and serves these objects like the built-in ones. `kubectl`,
[RBAC](../09-rbac/README.md), labels, namespaces and [Argo CD](../18-argocd/README.md) all work with them.

## Define a type

This CRD describes network switches in a data center:

```yaml title="crd.yaml"
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: switches.datacenter.example.com     # must be PLURAL.GROUP
spec:
  group: datacenter.example.com
  scope: Namespaced                         # or Cluster
  names:
    plural: switches
    singular: switch
    kind: Switch
    shortNames: ["sw"]
  versions:
    - name: v1
      served: true                          # available in the API
      storage: true                         # exactly one version is the stored one
      schema:
        openAPIV3Schema:
          type: object
          required: ["spec"]
          properties:
            spec:
              type: object
              required: ["dataCenter", "type"]
              properties:
                dataCenter:
                  type: string
                  description: Where it is, for example uksouth
                  x-kubernetes-validations:
                    - rule: "self == oldSelf"
                      message: "dataCenter can't be changed"
                rack:
                  type: integer
                  minimum: 1
                type:
                  type: string
                  enum: ["physical", "virtual"]
                ports:
                  type: integer
                  default: 24
              x-kubernetes-validations:
                - rule: "self.type != 'physical' || has(self.rack)"
                  message: "a physical switch needs a rack"
            status:
              type: object
              properties:
                phase:
                  type: string
      subresources:
        status: {}
      additionalPrinterColumns:
        - name: Type
          type: string
          jsonPath: .spec.type
        - name: Rack
          type: integer
          jsonPath: .spec.rack
        - name: Phase
          type: string
          jsonPath: .status.phase
        - name: Age
          type: date
          jsonPath: .metadata.creationTimestamp
```

Use a domain you own as the `group`, so that your types never clash with someone else's.

## Use it

```yaml title="switch.yaml"
apiVersion: datacenter.example.com/v1
kind: Switch
metadata:
  name: switch1
spec:
  dataCenter: uksouth
  rack: 280
  type: physical
```

```bash
kubectl apply -f crd.yaml
kubectl wait --for=condition=Established crd/switches.datacenter.example.com
kubectl apply -f switch.yaml
kubectl get sw
```

```text
NAME      TYPE       RACK   PHASE   AGE
switch1   physical   280            5s
```

The columns come from `additionalPrinterColumns`. Without them, you'd only see the name and the age. `PHASE` is empty
because nothing has filled in the status yet.

At this point, the object is only data. Nothing reacts to it. To make something happen, you need an
[operator](../12-operator/README.md).

## Validate as much as you can

A good schema refuses a mistake when someone applies it, rather than letting it fail later inside a controller.
Add a `description` to each field too: `kubectl explain` shows it.

| Tool | Checks | In the example |
|---|---|---|
| `type`, `required` | The shape of the object | `dataCenter` must be there |
| `enum`, `minimum`, `pattern`, `maxLength` | One value | `rack` starts at 1 |
| `default` | Nothing: it fills in a missing value | 24 `ports` |
| `x-kubernetes-validations` | Rules between fields or over time, in [CEL](https://kubernetes.io/docs/reference/using-api/cel/) | A physical switch needs a rack |

A rule that uses `oldSelf` compares the new value with the previous one. That's how you make a field immutable.

For example, a physical switch without a rack is rejected right away:

```text
The Switch "switch2" is invalid: spec: Invalid value: a physical switch needs a rack
```

Fields that aren't in the schema are **pruned**: the API server removes them before saving. `kubectl` refuses them, but
other clients may only get a warning. If a value seems to vanish, look for a typo or a missing field in the schema.

## Spec and status

By convention, an object has two halves:

- **`spec`** is what the user wants. People and Git write it.
- **`status`** is what's really there. Only the controller writes it.

`subresources.status` makes the API server enforce this. A normal `apply` can't change the status, and an update of the
status can't change the spec. It also lets you give a controller the right to update `switches/status` and nothing
else.

## Change the schema later

Adding an optional field is safe. Removing or renaming one, or making it required, breaks the objects that already
exist. For that, add a version:

1. Add `v2` with `served: true` and `storage: false`. If the fields differ, you also need a **conversion webhook**, a
   small service that translates between versions. Without one, Kubernetes changes only the `apiVersion`.
2. Move clients and manifests to `v2`, then make it the storage version.
3. Rewrite the stored objects, for example with `kubectl get switches -A -o yaml | kubectl replace -f -`.
4. Stop serving `v1`. Remove it once it's no longer listed in the CRD's `status.storedVersions`, which you have to
   update yourself.

It's a lot of work, so start with `v1alpha1` while the format is still moving.

## CRD or ConfigMap?

| Choose a **ConfigMap** when | Choose a **CRD** when |
|---|---|
| One application reads it as a file | A controller reacts to each object |
| The format belongs to the application | You want validation and `kubectl get` |
| There's one of them | There are many, owned by different teams |

Don't use custom resources as a database. They live in etcd, which is made for small amounts of configuration: about
1.5 MB per object at most, and no real queries.

## Inspect the ones you have

```bash
kubectl get crd                                              # all installed types
kubectl api-resources --api-group=datacenter.example.com
kubectl explain switch.spec                                  # the fields and their descriptions
kubectl get switches -A
```

:::warning
Deleting a CRD deletes every object of that type in the cluster. For this reason, Helm installs the CRDs in a
chart's `crds/` directory, but never upgrades or deletes them. After a major chart upgrade, check whether you have to
update its CRDs by hand.
:::

If a custom resource stays in `Terminating`, a **finalizer** is waiting for its controller to clean up. This usually
happens when the operator was uninstalled first. Reinstall it so that it can finish. Removing the finalizer by hand
works too, but may leave behind whatever the operator had created, such as a cloud disk.
