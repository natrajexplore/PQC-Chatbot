---
title: General Enterprise PQC Migration Checklist
level: intermediate
standard: NIST FIPS 203, FIPS 204, FIPS 205, CNSA 2.0, CISA PQC Roadmap
source_id: pqc-curriculum-checklist-01
vendor: all
product: general
os_version: all
---

# General Enterprise PQC Migration Checklist

This checklist extends PQC readiness beyond network router/firewall CLI configurations to cover the full enterprise application and security stack.

## 1. Data-at-Rest and Cryptographic Inventory (CBOM)
- Build a **Cryptographic Bill of Materials (CBOM)** covering applications, libraries (OpenSSL, BoringSSL, Java JCA), containers, cloud KMS, HSMs, and network appliances.
- Classify data by **confidentiality lifetime** ("how long must this stay secret?") and flag anything sensitive beyond 5–10 years as high **HNDL** priority.
- Upgrade symmetric encryption at rest from AES-128 to **AES-256** and weak hashes (MD5, SHA-1) to **SHA-384 / SHA-512**.

## 2. TLS and Web / API Traffic
- Enforce **TLS 1.3** and disable TLS 1.0/1.1 (and plan retirement of legacy TLS 1.2 RSA key transport).
- Enable **hybrid post-quantum key exchange** (such as `X25519MLKEM768`) on supported browsers, load balancers, CDNs, and reverse proxies.
- Validate packet sizes, MTU behavior, and middlebox/WAF inspection compatibility with larger post-quantum `ClientHello` / `ServerHello` messages.

## 3. SSH and Remote Administration
- Inventory SSH servers, bastion hosts, CI/CD runners, and automation clients for supported key exchange and host key algorithms.
- Enable **hybrid post-quantum SSH key exchange** (such as OpenSSH's `sntrup761x25519-sha512` or `mlkem768x25519-sha256` where available).
- Eliminate deprecated RSA-1024, DSA, and SHA-1 SSH host keys and signatures.

## 4. PKI, Certificates, and Identity
- Map every internal and external **Certificate Authority (CA)**, intermediate CA, and automated enrollment protocol (ACME, EST, SCEP).
- Shorten certificate lifetimes and automate renewal so future transitions to **ML-DSA** (or hybrid certificates) do not cause outages.
- Verify HSM, smart card, and identity provider (IdP) roadmaps for FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA) signature support.

## 5. Code, Software, and Firmware Signing
- Prioritize **software and firmware signing** early because deployed devices often verify signatures for 10+ years in the field.
- Track vendor support for hash-based signatures (**LMS/XMSS** or **SLH-DSA**) and **ML-DSA** for bootloaders, OS images, containers, and application packages.
- Integrate signature verification testing into CI/CD pipelines before switching production signing roots.
