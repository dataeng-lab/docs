---
title: Security
---

# Pod Security

[RBAC](../09-rbac/README.md) decides who can call the Kubernetes API. This page is about what a container can do once it
runs on a node.

A container isn't a virtual machine: it shares the kernel of the node. If an attacker gets into an application that runs
as root with extra privileges, they may reach the node, and from there every Pod and Secret on it. The aim is to leave
them as little as possible.

## Security context

By default, many images run as root. A **security context** removes the privileges an application doesn't need:

```yaml title="secure-pod.yaml"
apiVersion: v1
kind: Pod
metadata:
  name: secure-app
spec:
  securityContext:               # for all containers
    runAsNonRoot: true
    runAsUser: 1000
    runAsGroup: 3000
    fsGroup: 2000                # group that owns the files in mounted volumes
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: app
      image: busybox:1.36
      command: ["sh", "-c", "sleep 3600"]
      securityContext:           # for this container
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop: ["ALL"]
      volumeMounts:
        - name: tmp
          mountPath: /tmp
  volumes:
    - name: tmp
      emptyDir: {}
```

| Setting | Effect |
|---|---|
| `runAsNonRoot` | Refuses to start an image that runs as root |
| `allowPrivilegeEscalation: false` | A process can't gain more rights than its parent, through `sudo` for example |
| `capabilities: drop` | Removes the special rights of root, such as changing the network settings |
| `seccompProfile` | Blocks system calls that applications rarely need |
| `readOnlyRootFilesystem` | An attacker can't install tools. Mount an `emptyDir` where the application writes |

### When the application breaks

| Error | Fix |
|---|---|
| `container has runAsNonRoot and image will run as root` | Add `USER 1000` to the Dockerfile, or set `runAsUser` |
| `Permission denied` on a volume | Set `fsGroup` |
| `Permission denied` on port 80 | Listen on a port above 1024. The Service can still offer port 80 |
| `Read-only file system` | Mount an `emptyDir` on that path |

## Enforce it for everyone

**Pod Security Admission** is built in. A label on the namespace applies one of three levels:

| Level | Allows |
|---|---|
| `privileged` | Everything. For system namespaces only |
| `baseline` | What most images do by default. Blocks the known ways to reach the node: privileged containers, `hostPath`, the host's network |
| `restricted` | Only non-root Pods, with the settings of the example above. `readOnlyRootFilesystem` is recommended, but not required |

Each level can `enforce` (refuse the Pod), `warn` (show a message to the user) or `audit` (write it in the audit log).

A strict level can stop applications that already run. See what it would refuse, without changing anything:

```bash
kubectl label --dry-run=server --overwrite namespace dev \
    pod-security.kubernetes.io/enforce=restricted
```

Then block what's clearly dangerous, and warn about the rest:

```bash
kubectl label namespace dev \
    pod-security.kubernetes.io/enforce=baseline \
    pod-security.kubernetes.io/warn=restricted
```

Once the warnings are fixed, enforce `restricted`. Existing Pods aren't stopped: the rule applies when a Pod is created.
A refused Pod doesn't make the Deployment fail visibly, so look at the events of its ReplicaSet.

For your own rules, such as allowed registries or required labels, use a policy engine like
[Kyverno](../21-keyverno/README.md).

## Images

- **Start small.** A distroless or slim image has fewer packages, so fewer vulnerabilities, and no shell for an attacker.
  You can still debug it with [`kubectl debug`](../01-basics/kubectl/README.md#get-inside).
- **Scan** in CI, and regularly in the registry: new vulnerabilities appear in old images.
- **Pin** a version, or better a digest (`my-registry/app@sha256:...`). A tag can be moved to another image.
- **Never put a secret in an image.** It stays in its layers, even if a later line of the Dockerfile deletes it.

## Checklist

- [ ] People log in through OIDC or cloud IAM, not shared kubeconfig files.
- [ ] Each application has its own [service account](../09-rbac/README.md#service-accounts-for-applications), linked to a
  cloud role if needed.
- [ ] No `cluster-admin` for applications or CI.
- [ ] Containers run as non-root, without privilege escalation.
- [ ] Pod Security Admission is on for every application namespace.
- [ ] [Network policies](../15-network/README.md#network-policies) restrict traffic to databases.
- [ ] Secrets come from a [secrets manager](../02-configuration/README.md#secret), and etcd is encrypted at rest.
- [ ] Images are scanned, and pinned to a version or digest rather than `latest`.
- [ ] The cluster runs a supported version, and gets patches.
