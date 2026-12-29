---
title: ExternalDNS
---

# ExternalDNS

**ExternalDNS** keeps your public DNS in step with the cluster. It watches Services, Ingresses and Gateway API
routes, and creates the matching records in Route 53, Cloud DNS, Azure DNS and many other providers. Without it,
someone has to update DNS each time a load balancer changes.

## Install

This example is for Route 53. The Pod needs permission to change records, so link its service account to an IAM role
(EKS Pod Identity or IRSA) limited to one hosted zone. Don't give it access keys.

```yaml title="external-dns-values.yaml"
provider:
  name: aws
sources:
  - service
  - ingress
domainFilters:
  - example.com            # ignore every other domain
policy: upsert-only        # create and update, but never delete
registry: txt
txtOwnerId: dev-cluster    # must be different for each cluster
```

```bash
helm repo add external-dns https://kubernetes-sigs.github.io/external-dns/
helm repo update
helm upgrade --install external-dns external-dns/external-dns \
    --namespace external-dns --create-namespace \
    --values external-dns-values.yaml
```

## Use it

For an [Ingress](../05-services-ingress/README.md#ingress), there's nothing to add: the host names in its rules become
records. For a Service of type `LoadBalancer`, add an annotation:

```yaml
metadata:
  annotations:
    external-dns.alpha.kubernetes.io/hostname: api.example.com
```

The logs show each record it creates:

```bash
kubectl logs -n external-dns deployment/external-dns
dig +short api.example.com
```

### When the record doesn't appear

- **The load balancer has no address yet.** ExternalDNS waits for it. Check `EXTERNAL-IP` or `ADDRESS` with
  `kubectl get service,ingress`.
- **The name is outside `domainFilters`.** It's ignored silently.
- **Permission denied in the logs.** The service account isn't linked to the role, or the role is limited to another zone.
- **The record exists, but your laptop doesn't see it.** Your resolver remembers the previous answer until its TTL
  expires. Ask the DNS provider directly with `dig @NAME_SERVER api.example.com`.

## Avoid surprises

- ExternalDNS marks the records it creates with a TXT record that contains `txtOwnerId`, and leaves the others alone.
  Two clusters with the same ID would overwrite each other.
- `policy: sync` also deletes records when the object goes away. Start with `upsert-only`, and change it once you trust
  the setup. With `upsert-only`, remove old records yourself: a name that points to an address you no longer own can be
  taken over by someone else.
- Always set `domainFilters`. A wrong host name in a test Ingress could otherwise touch a production domain.
