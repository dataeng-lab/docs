---
title: Troubleshooting
---

# Troubleshooting

Start from what you see, and follow the chain until you find the first broken link. Most problems leave a clear message
somewhere. The difficulty is knowing where to look.

![Where to look: an application goes from Deployment to ReplicaSet to Pod to container to Service to Ingress. Under each one, the command that shows its problems: rollout status, describe replicaset, describe pod, logs, get endpointslices, and the logs of the Ingress controller](./img/where-to-look.excalidraw.svg)

## Start here

These four commands explain most problems:

```bash
kubectl get pods -n dev -o wide                          # state, restarts, node
kubectl describe pod POD -n dev                          # events, at the end
kubectl logs POD -n dev --previous                       # why the last container died
kubectl get events -n dev --sort-by=.lastTimestamp       # everything recent in the namespace
```

Then go to the section that matches:

| What you see | Go to |
|---|---|
| Fewer Pods than expected, or none | [Pods are missing](#pods-are-missing) |
| Pods that don't reach `Running`, or keep restarting | [Pods don't start](#pods-dont-start) |
| Pods are fine, but the application doesn't answer | [The application is unreachable](#the-application-is-unreachable) |
| It works, but slowly | [The application is slow](#the-application-is-slow) |
| Something stays in `Terminating` | [An object doesn't go away](#an-object-doesnt-go-away) |
| A node is `NotReady` | [A node is in trouble](#a-node-is-in-trouble) |
| `kubectl` itself returns an error | [kubectl fails](#kubectl-fails) |

And ask early: **what changed?** Most incidents follow a change.

```bash
kubectl rollout history deployment/web -n dev
helm history RELEASE -n dev
```

If a recent deployment is the likely cause, [roll back](../01-basics/controllers/deployment.md#when-an-update-fails) first
and look for the reason afterwards.

## Pods are missing

`kubectl get deployment` shows `1/3`, but there are no failing Pods to look at. The Deployment couldn't even create them,
and the reason is one level below, in the ReplicaSet:

```bash
kubectl describe replicaset -n dev -l app=web
```

| Message | Cause |
|---|---|
| `exceeded quota` | The namespace has reached its [quota](../07-resources/README.md#limits-per-namespace) |
| `must specify limits.memory` | A quota is set, but the container has no limits |
| `violates PodSecurity` | The namespace enforces a [security level](../10-security/README.md#enforce-it-for-everyone) |
| `admission webhook ... denied the request` | A policy, for example from [Kyverno](../21-keyverno/README.md) |
| `serviceaccount "..." not found` | The service account doesn't exist in this namespace |

Also check the simple cases: `replicas: 0`, or the wrong namespace.

## Pods don't start

### Pending

No node was chosen yet. The events say why: see
[Why is my Pod Pending?](../04-scheduler/taint-tolerations.md#why-is-my-pod-pending)

### ContainerCreating

A node was chosen, but the container can't start. After a minute or two, look at the events:

| Event | Cause |
|---|---|
| `FailedMount`, `configmap "..." not found` | A ConfigMap or Secret is missing from the namespace |
| `FailedAttachVolume`, `Multi-Attach error` | The [disk](../03-storages/README.md#when-a-volume-doesnt-mount) is still attached to another node |
| `FailedCreatePodSandBox` | The network plugin. Often, there are no IP addresses left |

### ImagePullBackOff

The full message is in the events. `not found` means a wrong name or tag. `unauthorized` or `denied` means that the
cluster can't log in to the registry: check `imagePullSecrets`, or the cloud role of the nodes. `toomanyrequests` means
that the registry limits you, which is common with anonymous pulls from Docker Hub.

`no match for platform` or `exec format error` means that the image was built for another processor. It often happens with
images built on an Apple laptop for amd64 nodes. Build them with `docker build --platform linux/amd64`.

### CrashLoopBackOff

The container starts, then stops, again and again. The exit code tells you a lot:

```bash
kubectl get pod POD -n dev -o jsonpath='{.status.containerStatuses[0].lastState.terminated}'
kubectl logs POD -n dev --previous
```

| Exit code | Meaning | Usual cause |
|---|---|---|
| 0 | It ended normally | A program that isn't a server. Use a [Job](../01-basics/controllers/job.md) |
| 1, 2 | The application failed | The logs say why: a missing variable, a database that doesn't answer |
| 126, 127 | The command can't run or doesn't exist | A mistake in `command`, or a missing file in the image |
| 137 | Killed by force | `OOMKilled`: raise the [memory limit](../07-resources/README.md#requests-and-limits). Otherwise, a failed liveness probe |
| 139 | Memory access error | A bug in a native library |
| 143 | Asked to stop | A failed [liveness probe](../06-observability/README.md#when-a-probe-fails), or a normal shutdown |

If the logs are empty, start the same image with a shell and run the command yourself:

```bash
kubectl debug POD -n dev -it --copy-to=debug --container=app -- sh
kubectl delete pod debug -n dev            # when you've finished
```

This makes a copy of the Pod, so the original isn't touched.

### Running, but not ready

The readiness probe fails, so the Pod gets no traffic. `kubectl describe pod` shows the answer that the probe received.

## The application is unreachable

Test from the inside to the outside. The first step that fails is the one to look at:

```bash
# 1. The application itself
kubectl port-forward pod/POD 8080:8080 -n dev
curl -v http://localhost:8080/health

# 2. The Service: does it have Pods?
kubectl get endpointslices -l kubernetes.io/service-name=web -n dev

# 3. The name and the network, from another Pod
kubectl run test -n dev --rm -it --restart=Never --image=busybox:1.36 -- wget -qO- -T 3 http://web

# 4. The Ingress
kubectl describe ingress web -n dev
```

| It fails at | Look at |
|---|---|
| 1 | The application: the port it listens on, its logs |
| 2 | The [selector of the Service](../05-services-ingress/README.md#when-it-doesnt-answer), or Pods that aren't ready |
| 3, with an unknown name | [DNS](../15-network/service-discovery.md#when-a-name-doesnt-resolve) |
| 3, with a timeout | A [network policy](../15-network/README.md#network-policies) |
| 3, with `connection refused` | `targetPort`, or an application that listens only on `127.0.0.1` |
| 4 | The [error code](../05-services-ingress/README.md#ingress) that the controller returns, then its logs |
| None of them | Outside the cluster: public DNS, the load balancer, a firewall, the [certificate](../13-cert-manager/README.md#when-the-certificate-doesnt-arrive) |

**It fails one time out of three?** One of the three Pods is probably broken but counts as ready. Compare their logs, and
improve the readiness probe.

## The application is slow

```bash
kubectl top pods -n dev --containers
kubectl top nodes
```

- **Close to its CPU limit:** it's being slowed down. Raise the [limit](../07-resources/README.md#requests-and-limits), or
  remove it.
- **Close to its memory limit:** a Java application can spend its time freeing memory before it's finally killed.
- **Neither:** it's probably waiting for something else, such as a database, an API or a disk. Adding Pods won't help, and
  can make it worse.
- **One Pod works while the others are idle:** look at
  [long-lived connections](../15-network/service-discovery.md#long-lived-connections).
- **Only calls to external services are slow:** look at the
  [`ndots` setting](../15-network/service-discovery.md#when-a-name-doesnt-resolve).

## An object doesn't go away

An object in `Terminating` is waiting for something. Find out what before you force anything.

**A Pod:** the application ignores `SIGTERM` and will be killed at the end of its grace period, or its node no longer
answers. If you're **sure** that the node is off, use `kubectl delete pod POD --force`. For a database, a mistake here can
[corrupt data](../01-basics/controllers/statefulset.md#what-surprises-people).

**A volume claim:** a Pod still uses it.

**A namespace or a custom resource:** a **finalizer** is waiting for a controller that may no longer exist. This lists what's
left in a namespace, and shows why it's stuck:

```bash
kubectl get namespace dev -o jsonpath='{range .status.conditions[*]}{.type}: {.message}{"\n"}{end}'

kubectl api-resources --verbs=list --namespaced -o name \
    | xargs -n 1 kubectl get -n dev --ignore-not-found --show-kind --no-headers
```

Reinstall the controller so that it can clean up. Removing the finalizer by hand is the last resort: whatever it was meant
to delete, such as a load balancer or a disk, stays and costs money.

## A node is in trouble

```bash
kubectl get nodes
kubectl describe node NODE          # Conditions, then Events
```

| Condition | Meaning |
|---|---|
| `Ready=Unknown` | The kubelet no longer answers: machine off, network cut, or out of memory |
| `Ready=False` | The kubelet answers but isn't healthy. Often the network plugin or the container runtime |
| `MemoryPressure`, `DiskPressure` | The node is evicting Pods. For the disk, look for large logs and old images |

If several nodes fail at the same time, look at what they share: a zone, a network, a recent change.

To look inside the machine without SSH:

```bash
kubectl debug node/NODE -it --image=busybox:1.36 --profile=sysadmin
chroot /host
journalctl -u kubelet --since "30 min ago" | tail -50
crictl ps -a
df -h
```

The debug Pod stays afterwards: delete it. This command gives full control of the machine, so few people should have the
right to use it.

On a managed cluster, it's often quicker to replace the node than to repair it:
[drain it](../04-scheduler/pod-disruption-budget.md#drain-a-node), then delete the machine.

## kubectl fails

| Error | Cause |
|---|---|
| `connection refused` to `localhost:8080` | No kubeconfig. Check `KUBECONFIG` and `kubectl config current-context` |
| `i/o timeout` | The API server isn't reachable: VPN, firewall, private cluster |
| `Unauthorized` | Your session has expired. Log in to your cloud provider again |
| `Forbidden` | You're logged in, but you don't have this right. See [RBAC](../09-rbac/README.md#roles-and-bindings) |
| `x509: certificate has expired` | On a kubeadm cluster, certificates last a year. Run `kubeadm certs check-expiration` |
| `no matches for kind` | The [CRD](../11-crd/README.md) isn't installed, or this `apiVersion` was [removed](../24-upgrades/README.md#find-removed-apis) |
| `failed calling webhook` | A controller that checks objects, such as Kyverno or cert-manager, is down |
| `field is immutable` | This field can't be changed. Delete the object and create it again |

The webhook one can block a whole cluster, because nothing can be created any more, including the Pods of the controller
itself. Look at the list with `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations`.

## Afterwards

- **Write down** the symptom, the cause and the fix. The next person will search for the symptom.
- **Ask why nobody was warned.** If users told you first, an alert is missing.
- **Put the fix in Git.** A change made with `kubectl edit` during the incident disappears at the next deployment, and the
  problem comes back.

Before you paste logs or manifests into a ticket or a chat, remove tokens, passwords and personal data. `kubectl
describe` hides the values of Secrets, but `-o yaml` doesn't.
