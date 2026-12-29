---
title: Argo CD
---

# GitOps with Argo CD

With **GitOps**, Git holds the desired state of the cluster, and a tool inside the cluster applies it. Nobody runs
`kubectl apply` on production:

- every change is a reviewed commit, and a rollback is a revert,
- CI doesn't need access to the cluster,
- manual changes are detected, and can be undone automatically.

**Argo CD** is the most common tool for this, with **Flux**.

## Install

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts \
    -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

kubectl port-forward service/argocd-server 8443:443 -n argocd      # https://localhost:8443
kubectl get secret argocd-initial-admin-secret -n argocd \
    -o jsonpath='{.data.password}' | base64 -d; echo
```

Log in as `admin`, change the password, then delete that Secret. For a team, connect your identity provider and turn the
`admin` account off. For anything lasting, pin a version instead of `stable`.

## Deploy an application

An `Application` links a path in Git to a namespace:

```yaml title="application.yaml"
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: my-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/my-org/my-app-deploy.git
    targetRevision: main
    path: chart                      # a Helm chart, Kustomize or plain manifests
  destination:
    server: https://kubernetes.default.svc
    namespace: my-app
  syncPolicy:
    syncOptions:
      - CreateNamespace=true
    automated:
      selfHeal: true                 # undo manual changes
      prune: true                    # delete what was removed from Git
```

`prune` is needed for Git to be the full truth, but it also means that deleting a file deletes the resource. Protect
stateful ones with the annotation `argocd.argoproj.io/sync-options: Prune=false`.

Argo CD looks at Git every few minutes. For a faster reaction, add a webhook from your Git server.

## Read the status

Each application has two separate states:

| State | Values | Says |
|---|---|---|
| **Sync** | `Synced`, `OutOfSync` | Does the cluster match Git? |
| **Health** | `Healthy`, `Progressing`, `Degraded`, `Missing` | Does it work? |

`Synced` and `Degraded` together mean that Argo CD did its job and the application is broken: look at its Pods, not at
Argo CD.

**Always `OutOfSync`?** Something in the cluster changes the object after each sync. The classic case is an
[HPA](../08-scaling/README.md#scaling-pods) that sets `replicas`. Remove the field from Git, or ignore it:

```yaml
spec:
  ignoreDifferences:
    - group: apps
      kind: Deployment
      jsonPointers:
        - /spec/replicas
  syncPolicy:
    syncOptions:
      - RespectIgnoreDifferences=true
```

## Control the order

Annotations on your manifests decide what runs when:

```yaml
metadata:
  annotations:
    argocd.argoproj.io/sync-wave: "-1"      # lower numbers first, 0 by default
```

For a database migration, use a [Job](../01-basics/controllers/job.md) as a **hook**. If it fails, the new version isn't
deployed:

```yaml title="migration.yaml"
apiVersion: batch/v1
kind: Job
metadata:
  name: migrate
  annotations:
    argocd.argoproj.io/hook: PreSync
    argocd.argoproj.io/hook-delete-policy: BeforeHookCreation
spec:
  backoffLimit: 1
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: migrate
          image: my-registry/my-app:1.4.0
          command: ["./migrate", "up"]
```

## Organise the repository

Keep the deployment manifests in a separate repository from the application code. A deployment then doesn't trigger a new
build, and you can restrict who approves changes to production.

1. CI tests the code, then builds and pushes an image.
2. CI commits the new tag to the deployment repository, or opens a pull request for production.
3. Argo CD sees the commit and applies it.

Use one directory per environment (`dev/`, `prod/`), for example with
[Kustomize overlays](../22-kustomize/README.md#an-overlay), rather than one branch each. Branches drift apart, and
merging between them brings changes you didn't want.

With many applications, don't create each `Application` by hand. An **ApplicationSet** generates them, here one for each
directory:

```yaml title="applicationset.yaml"
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: platform
  namespace: argocd
spec:
  goTemplate: true
  generators:
    - git:
        repoURL: https://github.com/my-org/platform.git
        revision: main
        directories:
          - path: apps/*
  template:
    metadata:
      name: "{{ .path.basename }}"
    spec:
      project: default
      source:
        repoURL: https://github.com/my-org/platform.git
        targetRevision: main
        path: "{{ .path.path }}"
      destination:
        server: https://kubernetes.default.svc
        namespace: "{{ .path.basename }}"
```

:::warning
Never put plain Secrets in the repository. See [ConfigMaps and Secrets](../02-configuration/README.md#secret) for the
alternatives. Also remember that whoever can merge into this repository can deploy to the cluster: protect its branches.
:::

## Go back

Revert the commit. If you roll back from the interface instead, automatic sync gets in the way: Argo CD refuses the
rollback until you turn it off, because Git would still say something else.
