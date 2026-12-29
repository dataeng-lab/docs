---
title: Selectors and Output
---

# Selectors and Output Formats

A real cluster has hundreds of objects. These options help you find the right ones and show only what matters.

## Labels, selectors and annotations

**Labels** are key-value pairs used to group and select objects. Services and Deployments find their Pods this
way.

```bash
kubectl label pod web tier=frontend              # add
kubectl label pod web tier=backend --overwrite   # change
kubectl label pod web tier-                      # remove
kubectl get pods --show-labels
```

```bash
kubectl get pods -l app=web,tier=frontend                     # both
kubectl get pods -l 'environment in (production,staging)'
kubectl get pods -l 'tier notin (frontend,cache)'
kubectl get pods -l app                                       # has the label, whatever its value
kubectl logs -l app=web --prefix --tail=50                    # logs of several Pods at once
kubectl delete pods -l app=web                                # check with "get" first
```

Agree on a few labels and put them on everything. Kubernetes
[recommends some](https://kubernetes.io/docs/concepts/overview/working-with-objects/common-labels/), such as
`app.kubernetes.io/name` and `app.kubernetes.io/version`. A `team` label also helps to share out the costs.

:::tip
Removing a label takes a Pod out of its Service and its Deployment, which starts a replacement. The Pod keeps running
without traffic, so you can examine it calmly. Delete it afterwards.
:::

**Annotations** hold information for people or tools, and can't be used to select. The commands are the same, with
`kubectl annotate`.

## Select by state

`--field-selector` filters on a few fields of the object itself:

```bash
kubectl get pods -A --field-selector status.phase=Pending
kubectl get pods -A --field-selector spec.nodeName=NODE       # everything on one node
kubectl get events -n dev --field-selector type=Warning
```

## Output formats

```bash
kubectl get deployment web -o yaml                            # the full object
kubectl get pods -o wide                                      # more columns: node, IP address
kubectl get pods -o name                                      # pod/web-..., for scripts
kubectl get pods -o custom-columns=NAME:.metadata.name,NODE:.spec.nodeName
kubectl get pods --sort-by=.metadata.creationTimestamp
kubectl get pods --sort-by='.status.containerStatuses[0].restartCount'
```

**JSONPath** extracts exact values:

```bash
kubectl get pod web -o jsonpath='{.status.podIP}'

# Every image in use in the cluster
kubectl get pods -A -o jsonpath='{range .items[*]}{.spec.containers[*].image}{"\n"}{end}' | sort -u
```

For anything more complex, `-o json` with [jq](https://jqlang.org/) is easier to read.

## Wait in a script

Don't use `sleep` in a pipeline. `kubectl wait` returns as soon as the condition is true, and fails after the timeout:

```bash
kubectl wait --for=condition=Available deployment/web -n dev --timeout=120s
kubectl wait --for=condition=Complete job/migrate -n dev --timeout=10m
```

If the Job fails, the second command still waits until the timeout, because `Complete` never comes.
