---
title: Kustomize
---

# Kustomize

The same application runs in dev and in production, with small differences: the number of replicas, the image tag, a few
settings. Copying the manifests for each environment works for a week, then the copies drift apart.

**Kustomize** keeps one set of plain manifests, the **base**, and describes only what changes in each environment, the
**overlays**. There are no templates: every file is valid YAML that you could apply as it is. It's built into `kubectl`,
so there's nothing to install.

```text
my-app/
├── base/
│   ├── kustomization.yaml
│   ├── deployment.yaml
│   └── service.yaml
└── overlays/
    ├── dev/
    │   └── kustomization.yaml
    └── prod/
        ├── kustomization.yaml
        └── resources.yaml
```

## The base

The base holds what all environments share. Its `kustomization.yaml` lists the files:

```yaml title="base/kustomization.yaml"
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - deployment.yaml
  - service.yaml
```

```yaml title="base/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 1
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: my-registry/api
          ports:
            - name: http
              containerPort: 8080
          envFrom:
            - configMapRef:
                name: api-config
```

```yaml title="base/service.yaml"
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api
  ports:
    - name: http
      port: 80
      targetPort: http
```

Leave the namespace and the image tag out of the base. Each overlay sets its own.

## An overlay

The production overlay starts from the base and lists its differences:

```yaml title="overlays/prod/kustomization.yaml"
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
resources:
  - ../../base

namespace: my-app-prod

labels:
  - pairs:
      environment: prod
    includeTemplates: true          # on the Pods too

images:
  - name: my-registry/api
    newTag: 1.4.0

replicas:
  - name: api
    count: 3

configMapGenerator:
  - name: api-config
    literals:
      - LOG_LEVEL=warning

patches:
  - path: resources.yaml
```

The common changes have their own field, as above. For everything else, write a **patch**: a piece of the manifest with
only the fields to add or change. Kustomize finds the object by its kind and name, and the container by its name:

```yaml title="overlays/prod/resources.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  template:
    spec:
      containers:
        - name: api
          resources:
            requests:
              cpu: 500m
              memory: 1Gi
            limits:
              memory: 1Gi
```

To remove a field or change one item in a list, use a JSON patch instead. It names an exact path:

```yaml
patches:
  - target:
      kind: Service
      name: api
    patch: |-
      - op: replace
        path: /spec/ports/0/port
        value: 8080
```

## Preview, then apply

```bash
kubectl kustomize overlays/prod          # print the final manifests
kubectl diff -k overlays/prod            # compare with the cluster
kubectl apply -k overlays/prod
```

Always look at the result before you apply it. In a pull request, the output of `kubectl kustomize` shows a reviewer what
really changes, which the overlay alone doesn't.

`kubectl` contains a fixed version of Kustomize (`kubectl version --client` shows it). If colleagues or CI get a different
result, compare the versions, or install the separate `kustomize` command and pin it.

## Generated ConfigMaps

`configMapGenerator` adds a hash of the content to the name:

```text
name: api-config-b6dh7b267t
```

Kustomize also updates every reference to it. When the content changes, so does the name, so the Deployment changes and
starts a [rollout](../01-basics/controllers/deployment.md#how-an-update-works). You no longer need to restart Pods by hand
after a configuration change.

The old ConfigMaps stay in the cluster, which is useful for a rollback. [Argo CD](../18-argocd/README.md) removes them if
`prune` is on.

There's also a `secretGenerator`. It reads its values from files or from the overlay itself, so it's easy to commit a
password by accident. Prefer a [secrets manager](../02-configuration/README.md#secret).

## Share optional parts

Some features are needed in several environments, but not in all: a monitoring sidecar, a stricter network policy. Put each
one in a **component** and include it where you want it:

```yaml title="components/network-policy/kustomization.yaml"
apiVersion: kustomize.config.k8s.io/v1alpha1
kind: Component
resources:
  - networkpolicy.yaml
```

```yaml
components:
  - ../../components/network-policy      # in the overlay
```

## Helm or Kustomize?

| | Helm | Kustomize |
|---|---|---|
| Works by | Filling in templates | Changing plain YAML |
| Good for | Packaging something that others install | Your own applications in a few environments |
| Users can change | What the author put in the values | Anything |
| Conditions and loops | Yes | No |
| Versions, history, rollback | Yes | No: use Git, or Argo CD |

Many teams use both: [Helm](../16-helm-chart/README.md) for third-party software, and Kustomize for their own services.

If a chart doesn't let you change a field, you can also render it with `helm template` and patch the result with
Kustomize. Keep this for exceptions, since you then lose Helm's release history.

## Common mistakes

- **`commonLabels`** also changes the selectors. A Deployment's selector can't be changed after creation, so adding a
  label this way to a running application fails with `field is immutable`. Use `labels`, as above, which leaves selectors
  alone.
- **Old field names.** Many tutorials use `bases`, `patchesStrategicMerge` and `patchesJson6902`. They're deprecated: use
  `resources` and `patches`. `kustomize edit fix` converts them.
- **Too many layers.** An overlay on top of an overlay on top of a base becomes impossible to follow. Two levels are
  enough for most applications.
- **A patch that matches nothing** stops the build with `no matches for Id`. The kind or the name is wrong.
- **Large differences between environments.** If the production overlay replaces half of the base, your tests in dev no
  longer prove much.
