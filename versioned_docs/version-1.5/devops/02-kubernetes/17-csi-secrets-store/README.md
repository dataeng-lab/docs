---
title: Secrets Store CSI
---

# Secrets from Vault in Pods

The **Secrets Store CSI driver** mounts secrets from an external manager as files in a Pod. The value goes from
[Vault](../../03-vault.md) to the Pod's memory, without being stored in a Kubernetes Secret.

1. The Pod starts with a service account.
2. The driver passes the Pod's token to Vault, which checks it with the Kubernetes API.
3. If the role allows it, Vault returns the secret.
4. The driver writes it to a file in the Pod.

The driver also has providers for AWS, Azure and Google Cloud. Only the parameters change.

## 1. Install the driver and Vault

```bash
helm repo add secrets-store-csi-driver https://kubernetes-sigs.github.io/secrets-store-csi-driver/charts
helm repo add hashicorp https://helm.releases.hashicorp.com
helm repo update

helm install csi-secrets-store secrets-store-csi-driver/secrets-store-csi-driver \
    --namespace kube-system

helm install vault hashicorp/vault \
    --namespace vault --create-namespace \
    --set "server.dev.enabled=true" \
    --set "injector.enabled=false" \
    --set "csi.enabled=true"
```

:::warning
Dev mode stores everything in memory and starts unsealed with a well-known root token. Use it only on a local
cluster.
:::

## 2. Configure Vault

Open a shell in the Vault Pod. In dev mode, it's already logged in:

```bash
kubectl exec -it vault-0 -n vault -- sh
```

Then store a secret, enable the Kubernetes auth method, and allow one service account to read one path:

```bash
# Test value, generated on the spot
vault kv put secret/orders-db password="$(head -c 18 /dev/urandom | base64)"

vault auth enable kubernetes
vault write auth/kubernetes/config \
    kubernetes_host="https://$KUBERNETES_PORT_443_TCP_ADDR:443"

vault policy write orders-read - <<EOF
path "secret/data/orders-db" {
  capabilities = ["read"]
}
EOF

vault write auth/kubernetes/role/orders \
    bound_service_account_names=orders-app \
    bound_service_account_namespaces=default \
    policies=orders-read \
    ttl=20m
```

In dev mode, the KV version 2 engine is already mounted at `secret/`. Its API path contains `data/`, which is why
the policy has it and `vault kv put` doesn't.

## 3. Describe what to mount

```yaml title="secretproviderclass.yaml"
apiVersion: secrets-store.csi.x-k8s.io/v1
kind: SecretProviderClass
metadata:
  name: orders-db
spec:
  provider: vault
  parameters:
    vaultAddress: "http://vault.vault:8200"
    roleName: "orders"
    objects: |
      - objectName: "db-password"
        secretPath: "secret/data/orders-db"
        secretKey: "password"
```

`objectName` becomes the file name, and `secretKey` is the key inside the Vault secret.

## 4. Use it in a Pod

```yaml title="pod.yaml"
apiVersion: v1
kind: ServiceAccount
metadata:
  name: orders-app
---
apiVersion: v1
kind: Pod
metadata:
  name: orders-app
spec:
  serviceAccountName: orders-app
  containers:
    - name: app
      image: busybox:1.36
      command: ["sleep", "3600"]
      volumeMounts:
        - name: secrets
          mountPath: /mnt/secrets
          readOnly: true
  volumes:
    - name: secrets
      csi:
        driver: secrets-store.csi.k8s.io
        readOnly: true
        volumeAttributes:
          secretProviderClass: orders-db
```

```bash
kubectl apply -f secretproviderclass.yaml -f pod.yaml
kubectl exec orders-app -- ls /mnt/secrets       # db-password
```

If the Pod stays in `ContainerCreating`, `kubectl describe pod orders-app` shows Vault's answer. "Permission denied"
usually means that the service account, its namespace or the policy path doesn't match the role.

## Good to know

- The secret is read when the Pod starts. Turn on `enableSecretRotation` in the driver to refresh the file, and make
  sure the application reads it again.
- If Vault is down, new Pods can't start. Run it with several replicas.
- If an application only reads environment variables, the driver can also create a Kubernetes Secret
  (`secretObjects`), but you lose the benefit of not storing it in the cluster.
