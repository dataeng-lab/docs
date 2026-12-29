---
title: Upgrades
---

# Cluster Upgrades

A new minor version of Kubernetes, such as 1.38, comes out about every four months. Only the
[three most recent](https://kubernetes.io/releases/patch-releases/) get fixes, so each one is supported for a little over a
year. After that, security problems are no longer corrected.

You can't skip versions on the control plane: from 1.35 to 1.38, you go through 1.36 and 1.37. A cluster left alone for two
years needs a long series of upgrades. Two or three small ones a year are much easier.

| Type | Example | Risk |
|---|---|---|
| **Patch** | 1.38.1 to 1.38.2 | Low: fixes only. Apply them quickly |
| **Minor** | 1.37 to 1.38 | Real: APIs can disappear and defaults can change. Prepare it |

## The order

The **control plane** always goes first, then the **nodes**. They don't have to match exactly, and the
[version skew policy](https://kubernetes.io/releases/version-skew-policy/) says how far apart they may be:

| Component | Compared with the API server |
|---|---|
| `kubelet`, `kube-proxy` | Never newer. Up to three minor versions older |
| Scheduler, controller manager | Never newer. Up to one version older |
| `kubectl` | One version older or newer |

So you can upgrade the control plane this week and the nodes next week. Don't leave them behind for long, though: the
nodes run your containers, and need security fixes too.

## Prepare

1. **Read the release notes** of the new version, especially the "Urgent Upgrade Notes", and those of your cloud
   provider.
2. **Find removed APIs**, as described below. This is what breaks most upgrades.
3. **Check your add-ons:** network plugin, Ingress controller, cert-manager, storage drivers, operators. Each one supports
   a range of Kubernetes versions, and some must be upgraded **before** the cluster.
4. **Look for what would block a node drain:** `kubectl get pdb -A`. A
   [budget](../04-scheduler/pod-disruption-budget.md#the-budget-that-blocks-everything) with 0 allowed disruptions stops
   everything.
5. **Take a [backup](../25-backup/README.md)**, and know how to restore it.
6. **Upgrade a test cluster first**, with the same add-ons, and leave it running for a few days.

### Find removed APIs

An object can change address over time. An Ingress was once `extensions/v1beta1`, and is now `networking.k8s.io/v1`. Old
addresses are announced as deprecated, then [removed](https://kubernetes.io/docs/reference/using-api/deprecation-guide/) in
a later version.

Objects already in the cluster aren't lost: the API server gives them back with the new address. What breaks is everything
that still **uses** the old one: manifests in Git, Helm charts, operators, scripts.

[Pluto](https://github.com/FairwindsOps/pluto) finds them in your files and your Helm releases. Run it in CI:

```bash
pluto detect-files -d manifests/ --target-versions k8s=v1.38.0
pluto detect-helm -o wide --target-versions k8s=v1.38.0
helm template my-app ./chart | pluto detect - --target-versions k8s=v1.38.0
```

It can't see what operators and scripts are calling. The API server remembers those requests:

```bash
kubectl get --raw /metrics | grep apiserver_requested_deprecated_apis
```

Each line is a deprecated API that someone has called since the API server started. The `removed_release` label says in
which version it disappears. If it's empty, no removal is planned. The list is cleared when the API server restarts, so
look at it over several days. On EKS,
[upgrade insights](https://docs.aws.amazon.com/eks/latest/userguide/view-cluster-insights.html) do this check for you, and
name the client that made the call.

## On a managed cluster

The provider upgrades the control plane when you ask, or automatically at the end of support. The rest is still your job:
APIs, add-ons, and usually the nodes.

| | Control plane | Nodes | Good to know |
|---|---|---|---|
| **EKS** | You start it. Automatic at the end of support | Node groups: you start it. Auto Mode: automatic | [Extended support](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html) gives more time, but costs much more per hour |
| **GKE** | Automatic, following a release channel | Automatic | Set maintenance windows, and exclude busy periods |
| **AKS** | You start it, or an auto-upgrade channel | The same, with a separate channel for the system image | Only recent versions are supported |

For example, on EKS with Terraform, change one version at a time and read the plan. It must say **update in place**, never
"replace":

```hcl
resource "aws_eks_cluster" "main" {
  name     = "platform"
  version  = "1.38"        # was 1.37
  role_arn = aws_iam_role.cluster.arn

  vpc_config {
    subnet_ids = var.private_subnet_ids
  }
}
```

During the upgrade, your applications keep running. The API may be unavailable for short moments, so avoid deploying at the
same time.

## Upgrade the nodes

There are three ways, from the most common to the most careful:

- **Rolling replacement:** new nodes join, old ones are drained and deleted. This is what managed node groups and Karpenter
  do.
- **In place:** drain a node, upgrade its packages, put it back. Usual on your own machines.
- **Blue/green:** create a complete second group of nodes, move the workloads, then delete the first one. It costs twice as
  much for a few hours, but going back is easy.

In all cases, Pods are evicted and start again elsewhere. If your applications have several replicas, a
[readiness probe](../06-observability/README.md), a [clean shutdown](../06-observability/README.md#stopping-cleanly) and a
[disruption budget](../04-scheduler/pod-disruption-budget.md), users don't notice.

Watch out for data workloads:

- **Long jobs** are killed by the drain. Upgrade outside the batch window, or let them finish first.
- **Databases and Kafka:** one Pod at a time, and wait until the data is replicated again before the next. A good
  [operator](../12-operator/README.md) handles this.

## With kubeadm

This follows the [official procedure](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/), on
Ubuntu or Debian. Take an [etcd snapshot](../25-backup/README.md#etcd-snapshots) first.

**1. On every node, switch to the repository of the new version.** Each minor version has its own:

```bash
sudo sed -i 's#/v1.37/#/v1.38/#' /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
apt-cache madison kubeadm            # the exact versions available
```

**2. On the first control plane node, upgrade kubeadm and then the control plane:**

```bash
sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm='1.38.1-*'
sudo apt-mark hold kubeadm

sudo kubeadm upgrade plan            # checks, and lists what will change
sudo kubeadm upgrade apply v1.38.1
```

This also renews the certificates of the control plane, which last a year.

**3. On the other control plane nodes, one at a time,** upgrade the `kubeadm` package in the same way, then run
`sudo kubeadm upgrade node` instead of `apply`.

**4. Upgrade the network plugin** if the new version requires it.

**5. On each node, one at a time, including the control plane, upgrade the kubelet.** On a worker, first upgrade the
`kubeadm` package and run `sudo kubeadm upgrade node`:

```bash
kubectl drain NODE --ignore-daemonsets --delete-emptydir-data      # from your machine

sudo apt-mark unhold kubelet kubectl                               # on the node
sudo apt-get install -y kubelet='1.38.1-*' kubectl='1.38.1-*'
sudo apt-mark hold kubelet kubectl
sudo systemctl daemon-reload
sudo systemctl restart kubelet

kubectl uncordon NODE                                              # from your machine
```

:::note cgroup v1
Recent kubelets refuse to start on a machine that still uses cgroup v1. Check your nodes before the upgrade:
`stat -fc %T /sys/fs/cgroup/` must print `cgroup2fs`. If it doesn't, upgrade the operating system first.
:::

## Check the result

```bash
kubectl get nodes                                          # all Ready, all on the new version
kubectl get pods -A | grep -vE 'Running|Completed'         # nothing new here
kubectl get --raw='/readyz?verbose'
```

Then test what users and pipelines really do: open the application, deploy something, let a CronJob run, check that metrics
and logs still arrive. Leave a day or more before upgrading the next cluster.

## If it goes wrong

Going back is hard, so don't count on it:

- **kubeadm** has no downgrade. You restore etcd and reinstall the old version, or build a new cluster.
- **EKS** can [roll back](https://docs.aws.amazon.com/eks/latest/userguide/rollback-cluster.html) the control plane to the
  previous minor version, for seven days after the upgrade. You have to move the nodes back first, and check the add-ons
  yourself.
- **Nodes** are the easy part. Keep the old group until you're satisfied, and move the workloads back if needed.

In practice, you usually fix forward: update the add-on or the manifest that broke. That's why the test cluster matters more
than the rollback plan.

For large jumps or risky changes, consider a **new cluster**: create it with the target version, deploy everything from Git
with [Argo CD](../18-argocd/README.md), then move the traffic. It's more work, but you can test in peace and go back by
changing DNS. The data still has to move, which is the hard part.
