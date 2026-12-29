---
title: ConfigMaps and Secrets
sidebar_label: Configuration
---

# ConfigMaps and Secrets

Configuration doesn't belong in the image. If it's outside, the same image runs in dev and in production.
Kubernetes has two objects for it: **ConfigMap** for ordinary settings and **Secret** for sensitive ones. Both are
limited to 1 MiB.

## ConfigMap

```yaml title="configmap.yaml"
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
data:
  LOG_LEVEL: info
  app.properties: |
    batch.size=500
    output.format=parquet
```

Or from the command line:

```bash
kubectl create configmap app-config --from-literal=LOG_LEVEL=info
kubectl create configmap app-config --from-file=app.properties       # the file name becomes the key
kubectl create configmap app-config --from-env-file=app.env          # one key per line
```

## Use it in a Pod

As environment variables, or as files:

```yaml
spec:
  containers:
    - name: app
      image: my-registry/app:1.4.0
      env:
        - name: LOG_LEVEL              # one key
          valueFrom:
            configMapKeyRef:
              name: app-config
              key: LOG_LEVEL
      envFrom:
        - configMapRef:                # all the keys of another ConfigMap
            name: common-config
      volumeMounts:
        - name: config
          mountPath: /etc/app          # /etc/app/app.properties
          readOnly: true
  volumes:
    - name: config
      configMap:
        name: app-config
```

| | Environment variables | Files |
|---|---|---|
| After a change | Pod must be restarted | Updated in about a minute, except with `subPath` |
| Good for | Simple values | Configuration files, certificates |

Either way, most applications read their configuration only at startup. Run `kubectl rollout restart` after a
change, or let Helm trigger it with a checksum annotation.

## Secret

A Secret works like a ConfigMap, with a type (`Opaque`, `kubernetes.io/tls`, `kubernetes.io/dockerconfigjson`).

:::danger Base64 is not encryption
The values of a Secret are only encoded. Anyone who can read the object can read the password. So never commit a
Secret manifest to Git, restrict who can `get` Secrets with [RBAC](../09-rbac/README.md), and turn on encryption at
rest for etcd.
:::

Create one without leaving the value in your shell history:

```bash
# A generated password
openssl rand -base64 24 | tr -d '\n' | \
    kubectl create secret generic db-credentials \
        --from-literal=username=airflow \
        --from-file=password=/dev/stdin

# A certificate
kubectl create secret tls web-tls --cert=tls.crt --key=tls.key
```

Use it as a file or as a variable:

```yaml
spec:
  containers:
    - name: app
      image: my-registry/app:1.4.0
      env:
        - name: DB_USERNAME
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: username
      volumeMounts:
        - name: db
          mountPath: /etc/secrets/db     # /etc/secrets/db/password
          readOnly: true
  volumes:
    - name: db
      secret:
        secretName: db-credentials
```

Prefer files for passwords. Environment variables are inherited by child processes, and often end up in crash
reports and debug pages.

In production, keep the values in a secrets manager and bring them into the cluster:

- **External Secrets Operator** copies them into Kubernetes Secrets.
- **Secrets Store CSI driver** mounts them as files, without creating a Secret. See
  [Secrets from Vault in Pods](../17-csi-secrets-store/README.md).
- **Sealed Secrets** or **SOPS** encrypt them, so that you can keep them in Git.

## Information about the Pod itself

The **downward API** passes the Pod's own details to the container, without calling the Kubernetes API:

```yaml
spec:
  containers:
    - name: app
      image: my-registry/app:1.4.0
      env:
        - name: POD_IP
          valueFrom:
            fieldRef:
              fieldPath: status.podIP
        - name: POD_NAMESPACE
          valueFrom:
            fieldRef:
              fieldPath: metadata.namespace
        - name: MEMORY_LIMIT_MIB
          valueFrom:
            resourceFieldRef:
              containerName: app
              resource: limits.memory
              divisor: 1Mi
      volumeMounts:
        - name: podinfo
          mountPath: /etc/podinfo
  volumes:
    - name: podinfo
      downwardAPI:
        items:
          - path: labels               # as a file, so it follows changes to the labels
            fieldRef:
              fieldPath: metadata.labels
```

It's useful for tagging logs and metrics, or for sizing a JVM heap from the memory limit.
