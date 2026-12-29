---
title: Install with kubeadm
---

# Install Kubernetes with kubeadm

Doing it once teaches you what a managed service does for you. These steps are for Ubuntu or Debian. Run steps 1 to 3
on every node.

**1. Prepare the system.** The kubelet expects swap to be off, and Pods need IP forwarding:

```bash
sudo swapoff -a                                   # also remove the swap line in /etc/fstab

cat <<EOF | sudo tee /etc/modules-load.d/k8s.conf
overlay
br_netfilter
EOF
sudo modprobe overlay
sudo modprobe br_netfilter

cat <<EOF | sudo tee /etc/sysctl.d/k8s.conf
net.bridge.bridge-nf-call-iptables  = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward                 = 1
EOF
sudo sysctl --system
```

**2. Install containerd**, using the systemd cgroup driver, like the kubelet:

```bash
sudo apt-get update && sudo apt-get install -y containerd
sudo mkdir -p /etc/containerd
containerd config default | sudo tee /etc/containerd/config.toml > /dev/null
sudo sed -i 's/SystemdCgroup = false/SystemdCgroup = true/' /etc/containerd/config.toml
sudo systemctl restart containerd
```

**3. Install the Kubernetes packages.** Each minor version has its own repository:

```bash
KUBE_VERSION=v1.35        # pick a supported version: https://kubernetes.io/releases/

sudo apt-get install -y apt-transport-https ca-certificates curl gpg
sudo mkdir -p /etc/apt/keyrings
KUBE_REPO="https://pkgs.k8s.io/core:/stable:/${KUBE_VERSION}/deb/"
KUBE_KEY=/etc/apt/keyrings/kubernetes-apt-keyring.gpg

curl -fsSL "${KUBE_REPO}Release.key" | sudo gpg --dearmor -o "$KUBE_KEY"
echo "deb [signed-by=${KUBE_KEY}] ${KUBE_REPO} /" | \
    sudo tee /etc/apt/sources.list.d/kubernetes.list

sudo apt-get update
sudo apt-get install -y kubelet kubeadm kubectl
sudo apt-mark hold kubelet kubeadm kubectl        # no accidental upgrades
```

:::note
Older guides use `apt.kubernetes.io` or `packages.cloud.google.com`. Those repositories no longer exist.
:::

**4. Create the control plane**, on the first node only:

```bash
sudo kubeadm init --pod-network-cidr=192.168.0.0/16

mkdir -p $HOME/.kube
sudo cp /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown "$(id -u):$(id -g)" $HOME/.kube/config
```

`admin.conf` gives full control of the cluster. Don't share it.

**5. Install a network plugin.** Nodes stay `NotReady` until you do. Follow the current instructions for
[Calico](https://docs.tigera.io/calico/latest/getting-started/kubernetes/) or
[Cilium](https://docs.cilium.io/en/stable/gettingstarted/), using the Pod range from step 4.

**6. Add the workers.** On the control plane, print the join command, then run it with `sudo` on each worker. Its
token expires after 24 hours:

```bash
kubeadm token create --print-join-command
```

## Check it

```bash
kubectl get nodes                        # all Ready
kubectl get pods -n kube-system          # all Running
kubectl create deployment web --image=nginx:1.27 --replicas=2
kubectl get pods -o wide                 # on the workers
```

| Problem | Look at |
|---|---|
| A node stays `NotReady` | The network plugin, then `sudo journalctl -u kubelet -e` on that node |
| `kubeadm init` stops at the kubelet check | Swap still on, or the cgroup driver of containerd |
| A worker can't join | The token has expired, or port 6443 is blocked between the machines |

To start again on a machine, run `sudo kubeadm reset`. It deletes the cluster data on it.

## What's still missing

This gives you a single control plane, so no high availability. For production, you'd also need:

- three control plane nodes behind a load balancer,
- [etcd backups](../../25-backup/README.md#etcd-snapshots), tested,
- a storage driver, an [Ingress controller](../../05-services-ingress/README.md#ingress) and monitoring,
- an [upgrade](../../24-upgrades/README.md) every few months, one minor version at a time, since
  each version is supported for about a year.

That's what you pay a managed service for.
