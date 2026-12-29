# Security services

Beyond IAM and encryption, Google Cloud has services for posture management, edge protection, access to internal apps and data exfiltration. These are the ones you meet most often.

## Security Command Center

The central security dashboard for an organization.

- Finds **misconfigurations** (public buckets, open firewall rules, service account keys), **vulnerabilities** (in VMs and containers) and **threats** (crypto mining, suspicious IAM grants, data exfiltration from BigQuery).
- Tiers: **Standard** (free, basic misconfiguration checks), **Premium** (threat detection, compliance reports, attack path simulation) and **Enterprise** (adds multicloud and SIEM/SOAR features).
- Findings can be exported to Pub/Sub or BigQuery for automation.

## Cloud Armor

WAF and DDoS protection at the edge of Google's network.

- Attached as a **security policy** to the backend services of an external Application Load Balancer (and some other load balancer types).
- Rules allow or deny by IP, geography, headers, or **preconfigured WAF rules** based on the OWASP Core Rule Set (SQL injection, XSS...).
- **Rate limiting** and throttling per client.
- **Adaptive Protection** uses ML to detect layer 7 DDoS attacks and suggests rules.
- Network-level (layer 3 and 4) DDoS protection is included by default for traffic going through Google's load balancers.

## Identity-Aware Proxy (IAP)

Gives users access to internal applications and VMs based on identity, without a VPN.

- Sits in front of App Engine, Cloud Run and backends behind an Application Load Balancer. Users sign in with their Google identity, and IAP checks IAM (`roles/iap.httpsResourceAccessor`) before forwarding the request.
- **Context-aware access:** add conditions such as device posture or IP range.
- **TCP forwarding:** SSH or RDP to VMs that have no external IP: `gcloud compute ssh my-vm --tunnel-through-iap`. You only open the firewall to IAP's IP range (`35.235.240.0/20`).

## VPC Service Controls

Draws a **service perimeter** around projects so that managed services such as BigQuery and Cloud Storage can only be reached from inside it.

- Protects against data exfiltration: even a user with valid credentials can't copy a BigQuery table to a bucket in a project outside the perimeter.
- Access levels allow specific IPs or identities from outside; ingress and egress rules allow specific exchanges between perimeters.
- Start in **dry-run mode**: it logs what would be blocked without blocking it.

## Sensitive Data Protection

Formerly Cloud Data Loss Prevention (DLP).

- **Inspection:** finds sensitive data (credit card numbers, emails, national IDs, custom patterns) in Cloud Storage, BigQuery, Datastore or text sent to the API.
- **De-identification:** masking, tokenization, format-preserving encryption, date shifting.
- **Discovery:** scans whole organizations or projects on a schedule and profiles BigQuery and Cloud SQL data for sensitivity.

## Other services

- **Binary Authorization:** only lets signed or approved container images deploy to GKE and Cloud Run.
- **Access Transparency** and **Access Approval:** logs, and optional approval, when Google staff access your content.
- **Assured Workloads:** enforces compliance controls (data location, personnel) for regulated workloads.
- **Cloud NGFW** (firewall policies with threat inspection) is covered in [VPC](../04-Network/00-vpc.md).
