---
title: kubectl
---

# kubectl

`kubectl` is the command-line client for the Kubernetes API. These are the commands you'll use every day.

## Create and update

Keep manifests in Git and use `apply`, which works for both creation and updates:

```bash
kubectl diff -f deployment.yaml      # what would change
kubectl apply -f deployment.yaml
kubectl apply -f manifests/          # a whole directory
kubectl delete -f deployment.yaml
```

`kubectl edit` changes the live object directly. It's handy for a test, but the change isn't in Git and the next
`apply` may undo it.

## Inspect

```bash
kubectl get pods -n dev -o wide              # with node and IP address
kubectl get pods -A                          # all namespaces
kubectl describe pod POD -n dev              # details and recent events
kubectl logs POD -n dev -f                   # follow the logs
kubectl logs POD -n dev --previous           # logs of the container that crashed
kubectl get events -n dev --sort-by=.lastTimestamp
kubectl top pods -n dev                      # CPU and memory, needs Metrics Server
```

## Get inside

```bash
kubectl exec -it POD -n dev -- sh
kubectl port-forward service/web 8080:80 -n dev          # reach it on localhost:8080
kubectl debug -it POD -n dev --image=busybox:1.36        # when the image has no shell
kubectl run tmp --rm -it --image=busybox:1.36 --restart=Never -- sh
```

## When a Pod doesn't start

| Status | Likely cause | Look at |
|---|---|---|
| `Pending` | No node has enough resources, a taint, or a volume that isn't bound | Events in `kubectl describe pod` |
| `ImagePullBackOff` | Wrong image name or tag, or no access to the registry | Events |
| `CrashLoopBackOff` | The application starts, then exits | `kubectl logs --previous` |
| `OOMKilled` | The container went over its memory limit | Last state in `kubectl describe pod` |
| `CreateContainerConfigError` | A ConfigMap or Secret is missing | Events |
| `Running` but not ready | The readiness probe fails | Probe settings, then the logs |

For everything else that can go wrong, see [Troubleshooting](../../23-troubleshooting/README.md).

To choose which cluster you're talking to, see [Contexts](../cluster.md#contexts).
