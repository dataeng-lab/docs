---
sidebar_position: 3
title: Helm Commands
---

# CKAD: Helm Commands

The exam asks you to use existing charts, not to write complex ones. For how charts work, see
[Helm](../../16-helm-chart/README.md).

## Find a chart

```bash
helm repo add NAME REPO_URL
helm repo update
helm repo ls
helm search repo KEYWORD
helm search repo NAME/CHART --versions            # all versions, not only the latest
helm show values NAME/CHART | less                # what can be configured
```

## Install and change a release

```bash
helm install RELEASE NAME/CHART -n NAMESPACE --create-namespace
helm install RELEASE NAME/CHART --set replicaCount=2 --version VERSION
helm upgrade RELEASE NAME/CHART -f values.yaml
helm upgrade RELEASE NAME/CHART --reuse-values --set image.tag=1.28
```

Without `--reuse-values` or `-f`, an upgrade that uses `--set` can drop the values you set before. Check them with
`helm get values RELEASE`.

## Inspect and repair

```bash
helm ls -A                                        # releases in all namespaces
helm ls -A --pending                              # releases stuck in an install
helm status RELEASE
helm get values RELEASE
helm get manifest RELEASE
helm history RELEASE
helm rollback RELEASE REVISION
helm uninstall RELEASE
```

Releases belong to a namespace. If `helm ls` shows nothing, you've probably forgotten `-n`.

## Write one

```bash
helm create my-chart
helm lint my-chart
helm template my-chart                            # print the manifests without installing
helm package my-chart
```
