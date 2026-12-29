---
title: Services and Ingress
---

# Services and Ingress

Every Pod gets its own IP address and can reach any other Pod directly. But Pods are replaced all the time, and
each new one has a new address. A **Service** gives them a stable one.

![Request path: a browser reaches a cloud load balancer, then the Ingress controller inside the cluster, which routes by host and path to the web Service or the api Service. Each Service spreads traffic over its Pods](./img/request-path.excalidraw.svg)

## Service

A Service finds its Pods by label and spreads traffic over those that are ready:

```yaml title="service.yaml"
apiVersion: v1
kind: Service
metadata:
  name: web
  namespace: dev
spec:
  type: ClusterIP
  selector:
    app: web
  ports:
    - name: http
      port: 80            # port of the Service
      targetPort: http    # name or number of the container port
```

Other Pods can now call `http://web` from the same namespace, or `http://web.dev` from another one. See
[Service discovery](../15-network/service-discovery.md).

| Type | Reachable from | Notes |
|---|---|---|
| `ClusterIP` | Inside the cluster | The default |
| `NodePort` | Outside, on every node | Uses a port in the 30000-32767 range. For demos |
| `LoadBalancer` | Outside | Creates a load balancer at the cloud provider, one per Service |
| `ExternalName` | Inside | A DNS alias for a host outside the cluster |
| Headless (`clusterIP: None`) | Inside | DNS returns the Pod addresses. Used with StatefulSets |

Use a `LoadBalancer` for what isn't HTTP, such as Kafka or a database. Many cloud providers make it **public** by default,
so check their annotations for an internal one. For HTTP, use one of the two options below.

## When it doesn't answer

First check that the Service found its Pods:

```bash
kubectl get endpointslices -l kubernetes.io/service-name=web -n dev
```

If the list is empty, either the selector doesn't match the labels of the Pods, or no Pod is ready:

```bash
kubectl get service web -n dev -o jsonpath='{.spec.selector}'
kubectl get pods -n dev --show-labels
```

If there are addresses, test each step, starting from the Pod:

```bash
kubectl port-forward pod/POD 8080:80 -n dev          # the application alone
kubectl port-forward service/web 8080:80 -n dev      # a Pod chosen by the Service
curl http://localhost:8080
```

`port-forward` goes directly to one Pod. If it works but other Pods can't reach the Service, look at
[network policies](../15-network/README.md#network-policies). Also check that the application listens on `0.0.0.0`: on
`127.0.0.1`, it answers `port-forward` and nobody else.

## Ingress

A `LoadBalancer` Service per application gets expensive. An **Ingress** shares one entry point between several
Services, and routes HTTP by host and path:

```yaml title="ingress.yaml"
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: web
  namespace: dev
spec:
  ingressClassName: traefik
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: api
                port:
                  name: http
          - path: /
            pathType: Prefix
            backend:
              service:
                name: web
                port:
                  name: http
```

- The **Ingress** is only a set of rules. Nothing happens without a controller.
- The **Ingress controller** is the reverse proxy that applies them. You install it yourself.
- The **IngressClass** says which controller handles which Ingress.

[Traefik](../19-traefik/README.md) is one of the controllers you can use, and
[cert-manager](../13-cert-manager/README.md) adds HTTPS.

:::warning ingress-nginx is retired
The community `ingress-nginx` controller, used in countless tutorials, was
[retired in March 2026](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) and no longer gets
security fixes. Use another controller (Traefik, HAProxy, the one from your cloud provider) or move to Gateway API.
:::

The error tells you how far the request went:

| You get | Where it stopped |
|---|---|
| Timeout | Before the controller: DNS, a firewall, or no load balancer |
| `404` from the controller | No rule matches this host and path, or `ingressClassName` is wrong |
| `502` | The controller found the Pod, but nothing listens on that port. Check `targetPort` |
| `503` | The Service has no ready Pod |

To test a rule before DNS exists, send the host name yourself:

```bash
curl --resolve shop.example.com:80:LOAD_BALANCER_IP http://shop.example.com/api
```

## Gateway API

**Gateway API** is the successor to Ingress. It does more without controller-specific annotations: header matching,
traffic splitting, protocols other than HTTP. It also splits the work between two teams.

The **platform team** owns the `Gateway`: ports, certificates, and who may use it.

```yaml title="gateway.yaml"
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: public
  namespace: gateways
spec:
  gatewayClassName: cilium            # from the controller you installed
  listeners:
    - name: https
      port: 443
      protocol: HTTPS
      hostname: "*.example.com"
      tls:
        certificateRefs:
          - name: wildcard-example-com    # a Secret of type kubernetes.io/tls
      allowedRoutes:
        namespaces:
          from: Selector
          selector:
            matchLabels:
              public-access: "true"
```

Each **application team** owns its `HTTPRoute`. This one sends 10% of the traffic to a new version:

```yaml title="httproute.yaml"
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: web
  namespace: dev                      # needs the label public-access=true
spec:
  parentRefs:
    - name: public
      namespace: gateways
  hostnames: ["shop.example.com"]
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /
      backendRefs:
        - name: web
          port: 80
          weight: 90
        - name: web-canary
          port: 80
          weight: 10
```

If a route has no effect, its status says why, for example that the Gateway doesn't accept its namespace:

```bash
kubectl describe httproute web -n dev
```

These types don't come with Kubernetes. Install the
[Gateway API CRDs](https://gateway-api.sigs.k8s.io/guides/) and a controller that supports them (Cilium, Traefik, Envoy
Gateway, Istio). Some managed clusters include both.

For a new platform, start here. Ingress still works, but no longer gets new features.
