---
title: User Certificate
---

# Give a User Certificate Access

Kubernetes has no user accounts. On a test cluster without OIDC, you can give someone access with a client certificate that
the cluster signs. The certificate's `CN` becomes the user name and `O` the group.

**1. The user** creates a private key and a signing request, and sends you only the request (`john.csr`):

```bash
openssl genrsa -out john.key 2048
openssl req -new -key john.key -out john.csr -subj "/CN=john/O=finance-analysts"
```

**2. You** send the request to the cluster and approve it. The certificate is valid for one day:

```bash
kubectl apply -f - <<YAML
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: john
spec:
  request: $(base64 < john.csr | tr -d '\n')
  signerName: kubernetes.io/kube-apiserver-client
  expirationSeconds: 86400
  usages: ["client auth"]
YAML

kubectl certificate approve john
kubectl get csr john -o jsonpath='{.status.certificate}' | base64 -d > john.crt
```

Check the `CN` and `O` before you approve: a request with `O=system:masters` would ask for full control of the cluster.

**3. The user** adds the certificate to their kubeconfig:

```bash
kubectl config set-credentials john --client-certificate=john.crt --client-key=john.key
kubectl config set-context john-finance --cluster=CLUSTER_NAME --namespace=finance --user=john
```

The private key stays with its owner. Never commit `*.key` files or a kubeconfig.

**4. You** give them rights. Until a [role binding](../../09-rbac/README.md#roles-and-bindings) names them or their group,
they can log in but can't do anything:

```bash
kubectl create rolebinding finance-view --clusterrole=view --group=finance-analysts -n finance
kubectl auth can-i list pods -n finance --as=john --as-group=finance-analysts
```

:::warning
A client certificate can't be revoked. If the key leaks, the only quick fix is to remove the role bindings, and the group
may be shared with others. Keep the duration short, and use OIDC for real users.
:::
