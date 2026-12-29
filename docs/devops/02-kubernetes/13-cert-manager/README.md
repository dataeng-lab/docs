---
title: cert-manager
---

# TLS with cert-manager

To serve HTTPS, an Ingress needs a certificate and its private key in a Secret of type `kubernetes.io/tls`. You can
create one by hand for a test. For anything lasting, let **cert-manager** issue and renew it.

For how certificates work, see [TLS and PKI](../../../security/03-cryptography/02-tls-pki.md).

## A self-signed certificate for tests

```bash
openssl req -x509 -nodes -days 30 -newkey rsa:2048 \
    -keyout tls.key -out tls.crt \
    -subj "/CN=app.example.com" -addext "subjectAltName=DNS:app.example.com"

kubectl create secret tls app-tls --key tls.key --cert tls.crt
rm tls.key
```

Browsers will show a warning, because no trusted authority signed it. Don't commit `tls.key`, even for a test
certificate: add `*.key` to `.gitignore`.

## Install cert-manager

```bash
helm install cert-manager oci://quay.io/jetstack/charts/cert-manager \
    --namespace cert-manager --create-namespace \
    --set crds.enabled=true
kubectl get pods -n cert-manager
```

It adds these objects:

| Object | Role |
|---|---|
| `Issuer` | An authority that can sign certificates, for one namespace |
| `ClusterIssuer` | The same, for the whole cluster |
| `Certificate` | A certificate you want, and the Secret to store it in |

## Let's Encrypt

**ACME** authorities such as Let's Encrypt check that you control the domain before signing:

- **HTTP-01:** they fetch a file from your domain over port 80. Simple, but the application must be reachable from
  the internet.
- **DNS-01:** they look for a DNS record. It works for internal applications, and is the only way to get wildcard
  certificates.

Start with the staging server, because the production one has strict rate limits:

```yaml title="issuer.yaml"
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-staging
spec:
  acme:
    server: https://acme-staging-v02.api.letsencrypt.org/directory
    privateKeySecretRef:
      name: letsencrypt-staging-account     # created by cert-manager
    solvers:
      - http01:
          ingress:
            ingressClassName: traefik
```

When it works, create a second issuer with `https://acme-v02.api.letsencrypt.org/directory`.

## Use it in an Ingress

Add an annotation, and cert-manager creates the certificate and fills the Secret:

```yaml title="ingress-tls.yaml"
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: app
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-staging
spec:
  ingressClassName: traefik
  tls:
    - hosts:
        - app.example.com          # must match the host below
      secretName: app-tls
  rules:
    - host: app.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: app
                port:
                  number: 80
```

## When the certificate doesn't arrive

Follow the chain of objects. The reason is usually in the events of the last one:

```bash
kubectl get certificate,certificaterequest,order,challenge
kubectl describe challenge
```

Common causes: the DNS record doesn't point to the Ingress yet, port 80 is closed, or `ingressClassName` is wrong.

Even with automatic renewal, alert on certificates that expire within two weeks. cert-manager exports the date as a
Prometheus metric.
