---
title: Traefik
---

# Traefik

**Traefik** is an [Ingress controller](../05-services-ingress/README.md#ingress): a reverse proxy that routes HTTP
traffic from outside the cluster to your Services. It watches the Kubernetes API, so a new route works within seconds,
without a restart.

It has four building blocks:

| Block | Role |
|---|---|
| **Entry point** | A port it listens on: `web` (80) and `websecure` (443) |
| **Router** | A rule: which host and path go where |
| **Middleware** | Changes the request or response on the way: redirect, authentication, rate limit |
| **Service** | The Pods that answer |

## Install

```yaml title="traefik-values.yaml"
ports:
  web:
    http:
      redirections:
        entryPoint:              # send all HTTP traffic to HTTPS
          to: websecure
          scheme: https
          permanent: true
```

```bash
helm repo add traefik https://traefik.github.io/charts
helm repo update
helm upgrade --install traefik traefik/traefik \
    --namespace traefik --create-namespace \
    --version CHART_VERSION \
    --values traefik-values.yaml

kubectl get service traefik -n traefik       # EXTERNAL-IP: point your DNS here
```

The names of the values have changed several times between major versions of the chart. If a setting has no effect,
compare it with `helm show values traefik/traefik`.

## Route traffic

Traefik understands standard Ingress objects. Its own `IngressRoute` gives more control:

```yaml title="ingressroute.yaml"
apiVersion: traefik.io/v1alpha1
kind: IngressRoute
metadata:
  name: shop
  namespace: dev
spec:
  entryPoints:
    - websecure
  routes:
    - match: Host(`shop.example.com`) && PathPrefix(`/api`)
      kind: Rule
      middlewares:
        - name: api-rate-limit
      services:
        - name: api
          port: 80
    - match: Host(`shop.example.com`)
      kind: Rule
      services:
        - name: web
          port: 80
  tls:
    secretName: shop-tls
```

The longest rule is tried first, so `/api` wins over the general one.

| | Ingress | IngressRoute | Gateway API |
|---|---|---|---|
| Works with other controllers | Yes | No | Yes |
| Middlewares | Through annotations | Yes | As an extension |
| Use it for | Existing manifests, third-party charts | Features that only Traefik has | New platforms |

### The certificate

[cert-manager](../13-cert-manager/README.md) reacts to an annotation on an Ingress, but not on an `IngressRoute`. Ask for
the certificate yourself:

```yaml title="certificate.yaml"
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: shop
  namespace: dev
spec:
  secretName: shop-tls           # the one used in the IngressRoute
  dnsNames:
    - shop.example.com
  issuerRef:
    kind: ClusterIssuer
    name: letsencrypt-staging
```

## Middlewares

A **middleware** is an object that you define once and use in several routes:

```yaml title="middlewares.yaml"
apiVersion: traefik.io/v1alpha1
kind: Middleware
metadata:
  name: api-rate-limit
  namespace: dev
spec:
  rateLimit:
    average: 50            # requests per second, for each client address
    burst: 100
---
apiVersion: traefik.io/v1alpha1
kind: Middleware
metadata:
  name: strip-api
  namespace: dev
spec:
  stripPrefix:
    prefixes: ["/api"]     # the application receives /orders instead of /api/orders
```

With a standard Ingress, refer to one with its namespace in front of its name:

```yaml
metadata:
  annotations:
    traefik.ingress.kubernetes.io/router.middlewares: dev-api-rate-limit@kubernetescrd
```

Behind a load balancer, all requests can seem to come from the same address, and a rate limit then blocks everyone at
once. Pass on the real one, with the PROXY protocol or `externalTrafficPolicy: Local` on the Service.

## The dashboard

It shows every route and its errors, which makes it the best place to start when something returns a 404. Don't expose it
to the internet. Turn it on in the values (`ingressRoute.dashboard.enabled: true`), then open it through a tunnel:

```bash
kubectl port-forward deployment/traefik 8080:8080 -n traefik
# then open http://localhost:8080/dashboard/
kubectl logs deployment/traefik -n traefik       # wrong names of Services or middlewares show up here
```
