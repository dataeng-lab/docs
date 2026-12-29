---
sidebar_position: 1
title: Exam and Useful Commands
---

# CKAD: Exam and Useful Commands

The **Certified Kubernetes Application Developer** exam is practical: two hours in a terminal, on real clusters, with no
multiple-choice questions. You can use the official Kubernetes documentation during the exam.

| Domain | Weight | Pages to review |
|---|---|---|
| Application design and build | 20% | [Pod](../../01-basics/controllers/pod.md), [Job](../../01-basics/controllers/job.md), [Storage](../../03-storages/README.md) |
| Application deployment | 20% | [Deployment](../../01-basics/controllers/deployment.md), [Helm](../../16-helm-chart/README.md), [Kustomize](../../22-kustomize/README.md) |
| Observability and maintenance | 15% | [Probes](../../06-observability/README.md), [kubectl](../../01-basics/kubectl/README.md), [Troubleshooting](../../23-troubleshooting/README.md) |
| Environment, configuration and security | 25% | [Configuration](../../02-configuration/README.md), [Resources](../../07-resources/README.md), [RBAC](../../09-rbac/README.md), [Security](../../10-security/README.md), [Custom resources](../../11-crd/README.md) |
| Services and networking | 20% | [Services and Ingress](../../05-services-ingress/README.md), [Network policies](../../15-network/README.md#network-policies) |

The content follows Kubernetes releases, so check the [official page](https://www.cncf.io/training/certification/ckad/)
before you book.

Time is the main difficulty. Generating manifests instead of typing them is the best way to save minutes.

## Generate YAML

`--dry-run=client -o yaml` prints a manifest without creating anything:

```bash
kubectl run web --image=nginx:1.27 --port=80 --labels=app=web --dry-run=client -o yaml > pod.yaml
kubectl create deployment web --image=nginx:1.27 --replicas=3 --dry-run=client -o yaml > deployment.yaml
kubectl create job once --image=busybox:1.36 --dry-run=client -o yaml -- date > job.yaml
kubectl create cronjob report --image=busybox:1.36 --schedule="0 6 * * *" \
    --dry-run=client -o yaml -- /bin/sh -c "date" > cronjob.yaml
kubectl create ingress web --class=traefik --rule="shop.example.com/*=web:80" \
    --dry-run=client -o yaml > ingress.yaml
kubectl create quota dev-quota --hard=requests.cpu=1,requests.memory=1Gi,pods=10 \
    --dry-run=client -o yaml > quota.yaml
```

`kubectl expose` reads the labels of an object that exists, so create the Deployment first:

```bash
kubectl expose deployment web --port=80 --type=NodePort --dry-run=client -o yaml > service.yaml
```

Some objects have no generator, such as a NetworkPolicy or a PersistentVolumeClaim. Copy an example from the
documentation, and know where to find it before the exam.

When you don't remember a field, ask the cluster. It's faster than searching the site:

```bash
kubectl explain pod.spec.containers.livenessProbe
kubectl explain cronjob.spec --recursive | less
kubectl api-resources
```

## Create several objects

```bash
for i in 1 2 3; do kubectl run "web$i" --image=nginx:1.27 --labels=app=v1; done
kubectl run web --image=nginx:1.27 --port=80 --expose      # a Pod and its Service
```

## Change an existing object

```bash
kubectl set image deployment/web nginx=nginx:1.28
kubectl set env deployment/web LOG_LEVEL=debug
kubectl set resources deployment/web --requests=cpu=100m,memory=128Mi
kubectl edit deployment web
```

Most fields of a Pod can't be changed. Export it, edit the file, and recreate it:

```bash
kubectl get pod web -o yaml > pod.yaml
kubectl replace --force -f pod.yaml        # deletes, then creates
```

## Save keystrokes

```bash
alias k=kubectl
export do="--dry-run=client -o yaml"       # k run web --image=nginx $do
kubectl config set-context --current --namespace=NAMESPACE
kubectl delete pod web --now               # don't wait for the grace period
```

Set up your editor for YAML, for example in `~/.vimrc`:

```text
set expandtab tabstop=2 shiftwidth=2
```

## On the day

- **Read which cluster and namespace to use** for each question, and set them first. Working in the wrong place is the
  most common way to lose points.
- **Check your work.** `kubectl get` the object, and test it: `kubectl exec`, `curl` from a temporary Pod.
- **Don't get stuck.** After a few minutes, mark the question and move on. Parts of an answer can earn points.
