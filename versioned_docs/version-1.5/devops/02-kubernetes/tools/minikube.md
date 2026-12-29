---
sidebar_position: 1
title: minikube and kind
---

# A Cluster on Your Laptop

**minikube** and **kind** both create a cluster on your machine. They're the quickest way to try what you read here,
and you can't break anything that matters.

| | minikube | kind |
|---|---|---|
| Nodes are | A virtual machine or a container | Containers |
| Strong point | Ready-made add-ons: dashboard, metrics, Ingress | Fast, several nodes, easy to recreate |
| Best for | Learning | CI, testing on several nodes |

Both need Docker or a similar tool. Docker Desktop also has its own Kubernetes option, which is enough for simple tests.

## minikube

```bash
brew install minikube kubectl       # see the minikube site for Linux and Windows
minikube start --cpus=4 --memory=8g
kubectl get nodes
```

```bash
minikube addons list
minikube addons enable metrics-server     # needed by kubectl top and the HPA
minikube dashboard --url
minikube service web --url                # reach a Service from the laptop
minikube image load my-app:dev            # use a local image without a registry
minikube stop                             # keep the cluster
minikube delete                           # remove it
```

## kind

**kind** runs each node as a container. It starts quickly, which makes it a good fit for CI:

```yaml title="kind.yaml"
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
  - role: control-plane
  - role: worker
  - role: worker
```

```bash
kind create cluster --name lab --config kind.yaml
kind load docker-image my-app:dev --name lab      # use a local image without a registry
kind delete cluster --name lab
```

If a local image gives `ImagePullBackOff` although you loaded it, its tag is probably `latest`: Kubernetes then always
asks the registry. Use another tag, such as `dev`.

## Your first application

Both tools switch your [context](../01-basics/cluster.md#contexts) to the new cluster. Check it, then deploy something:

```bash
kubectl config current-context                    # minikube, or kind-lab

kubectl create deployment web --image=nginx:1.27 --replicas=2
kubectl expose deployment web --port=80
kubectl get pods -o wide
kubectl port-forward service/web 8080:80          # then open http://localhost:8080
```

In another terminal, delete a Pod and watch Kubernetes replace it:

```bash
kubectl delete pod POD
kubectl get pods --watch
```

Then clean up:

```bash
kubectl delete deployment,service web
```

## What's different from a real cluster

- A `LoadBalancer` Service stays `<pending>`, because there's no cloud provider to create one. Use `port-forward`,
  `minikube tunnel`, or
  [cloud-provider-kind](https://github.com/kubernetes-sigs/cloud-provider-kind).
- Volumes are directories inside the node. They disappear with the cluster.
- Everything shares the memory of your laptop. A small Spark or Airflow installation already needs 6 to 8 GB.
