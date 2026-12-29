---
sidebar_position: 2
title: Rancher
---

# Rancher

**Rancher** is a web interface to manage many clusters from one place, wherever they run: EKS, GKE, AKS, or your own
machines. It adds:

- **one login** for all clusters, connected to your identity provider,
- **shared permissions:** a *project* groups several namespaces, with its own members and quotas,
- **cluster creation**, with its own distributions, RKE2 and K3s,
- **a catalogue** of Helm charts, and a view of workloads, logs and events.

It doesn't replace Kubernetes: your clusters keep running if Rancher is down.

## Try it

```bash
docker run -d --name rancher --restart=unless-stopped --privileged \
    -p 80:80 -p 443:443 \
    -v /opt/rancher:/var/lib/rancher \
    rancher/rancher:VERSION

docker logs rancher 2>&1 | grep "Bootstrap Password:"       # for the first login
```

Open `https://localhost`. Your browser will warn you about the certificate, which is self-signed.

This is for a test only. The container is `--privileged`, so it has nearly full control of the machine, and there's a
single copy of the data.

## Install it for real

Use a small cluster dedicated to Rancher, with three nodes and [cert-manager](../13-cert-manager/README.md):

```bash
helm repo add rancher-stable https://releases.rancher.com/server-charts/stable
helm repo update
helm install rancher rancher-stable/rancher \
    --namespace cattle-system --create-namespace \
    --set hostname=rancher.example.com

kubectl rollout status deployment/rancher -n cattle-system
```

Rancher holds administrator access to every cluster it manages. Don't expose it to the internet, require
multi-factor authentication, and back it up. Before you upgrade, check which Kubernetes versions the new release
supports.

## Do you need it?

For one or two managed clusters, the cloud console, [Argo CD](../18-argocd/README.md) and Grafana cover the same needs
with less to maintain. Rancher becomes useful with many clusters, several teams, or your own hardware.
