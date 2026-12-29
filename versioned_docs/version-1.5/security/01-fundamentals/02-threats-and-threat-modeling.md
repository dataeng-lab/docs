---
title: Threats & Threat Modeling
---

# Threats & Threat Modeling

## Vocabulary

- **Asset**: something worth protecting (a customer table, an API key, a Kafka topic).
- **Threat**: a potential cause of harm. It can be **external** (attackers, malware) or **internal** (a
  careless employee, a malicious insider, a misconfigured job).
- **Vulnerability**: a weakness that a threat can use (a public S3 bucket, an unpatched Log4j, a hard-coded
  password).
- **Exploit**: a concrete way of taking advantage of a vulnerability.
- **Risk**: likelihood × impact. Security work is about reducing the highest risks first.

## Common threats to data platforms

| Threat | Example |
|---|---|
| Leaked credentials | Cloud access key committed to Git, database password printed in Airflow logs |
| Misconfigured storage | Bucket or container left publicly readable |
| Over-privileged identities | One service account with admin rights shared by every pipeline |
| Insider misuse | An analyst exports a full customer table to a personal laptop |
| Data exfiltration | Compromised notebook copies data to an external endpoint |
| Supply chain | Malicious PyPI package or compromised connector image |
| Injection | SQL built by string concatenation from untrusted input in a data API |
| Ransomware / destruction | Attacker deletes or encrypts the lake. Backups share the same credentials |
| Unpatched components | Known CVEs in Hadoop, Kafka, or JDBC drivers |

## Threat modeling a pipeline

Threat modeling means looking at a design and asking "what can go wrong?" before it is built. A lightweight
process:

1. **Draw the data flow**: sources, ingestion, storage zones, processing jobs, consumers. Mark **trust
   boundaries**: internet ↔ VPC, VPC ↔ SaaS, raw zone ↔ curated zone.
2. **Identify threats** at each element and each boundary. **STRIDE** is a useful checklist:

| STRIDE | Question for a pipeline |
|---|---|
| **S**poofing | Can someone pretend to be the ingestion service or a Kafka producer? |
| **T**ampering | Can files be changed in the landing zone before they are processed? |
| **R**epudiation | Could we prove who ran a `DELETE` on a table last Tuesday? |
| **I**nformation disclosure | Can PII leak through logs, temp files, or a BI extract? |
| **D**enial of service | Can a runaway query or producer flood starve the cluster? |
| **E**levation of privilege | Can a notebook user run code as the cluster's service role? |

3. **Choose mitigations** for each threat: accept, reduce, transfer, or avoid.
4. **Revisit** when the design changes (new source, new consumer, new cloud service).

## Reducing exposure

- **Identity**: role-based access, least privilege, separation of duties, MFA for humans, short-lived
  credentials for machines.
- **Network**: private endpoints, segmentation between environments (dev/staging/prod), no public database
  endpoints.
- **Data**: classify, encrypt, mask, and minimise. Data you never collected cannot leak.
- **Detection**: audit logs, alerts on unusual access, and deception techniques such as honeypot tables or
  canary tokens.

## Useful tools

- [Have I Been Pwned](https://haveibeenpwned.com/): check whether accounts appear in known breaches.
- [gitleaks](https://github.com/gitleaks/gitleaks) and [trufflehog](https://github.com/trufflesecurity/trufflehog): find secrets in Git history.
- [OWASP Threat Dragon](https://owasp.org/www-project-threat-dragon/): free threat-modeling diagrams.
