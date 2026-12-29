---
sidebar_position: 2
title: Configuration Commands
---

# CKAD: Configuration Commands

The largest domain of the exam is about configuration and security. These commands cover most of it. For the concepts,
see [Configuration](../../02-configuration/README.md).

## ConfigMap

```bash
kubectl create configmap config --from-literal=foo=one --from-literal=bar=two
kubectl create configmap config --from-file=config.txt              # key: config.txt
kubectl create configmap config --from-file=settings=config.txt     # key: settings
kubectl create configmap config --from-env-file=config.env          # one key per line
kubectl get configmap config -o yaml
```

Use it in a container:

```yaml
env:
  - name: OPTION              # one key
    valueFrom:
      configMapKeyRef:
        name: options
        key: var5
envFrom:
  - configMapRef:             # all keys
      name: another-config
```

## Secret

```bash
kubectl create secret generic my-secret --from-file=username
kubectl get secret my-secret -o jsonpath='{.data.username}' | base64 -d
```

It's used in the same way, with `secretKeyRef` and `secretRef`. In a volume, the field is `secret.secretName`, while a
ConfigMap uses `configMap.name`.

## Service account

```bash
kubectl create serviceaccount my-user
kubectl get serviceaccounts -A
kubectl create token my-user                                   # a short-lived token
kubectl set serviceaccount deployment/web my-user
```

## Permissions

```bash
kubectl create role pod-reader --verb=get,list,watch --resource=pods
kubectl create rolebinding pod-reader --role=pod-reader --serviceaccount=dev:my-user
kubectl auth can-i list pods -n dev --as=system:serviceaccount:dev:my-user      # check it
```

`--serviceaccount` takes `NAMESPACE:NAME`. See [RBAC](../../09-rbac/README.md).

## Security context

There's no command for this one, so learn where each field goes:

```yaml
spec:
  securityContext:            # the Pod: users and groups
    runAsUser: 1000
    fsGroup: 2000
  containers:
    - name: app
      image: busybox:1.36
      securityContext:        # the container: also capabilities
        allowPrivilegeEscalation: false
        capabilities:
          add: ["NET_ADMIN"]
```

`capabilities` exists only at the container level, and `fsGroup` only at the Pod level.

## Check a Service

```bash
kubectl get services
kubectl get endpointslices                                     # empty: wrong selector, or no Pod ready
kubectl run tmp --rm -it --restart=Never --image=busybox:1.36 -- wget -qO- -T 3 http://web
```
