---
title: Cisco ISE PQC Readiness, PKI, EAP-TLS, and Transport Security
level: intermediate
standard: CNSA 2.0, NIST FIPS 203, FIPS 204
source_id: cisco-ise-pqc-readiness-01
vendor: cisco
product: ise
os_version: "3.x"
---

# Cisco ISE Post-Quantum Cryptography Readiness

## Why Cisco ISE Is Priority 1
Cisco Identity Services Engine (ISE) terminates high-value authentication and PKI trust paths across enterprise campuses and data centers:
- **EAP-TLS / PEAP / TEAP** 802.1X authentication
- **RADIUS / RadSec (RADIUS over TLS)** and **TACACS+** device administration
- **Admin UI, pxGrid, and internal node-to-node TLS**
- **Certificate lifecycle (SCEP / EST / internal CA)**

## Practical PQC-Readiness Steps on Cisco ISE 3.x
1. **Enforce TLS 1.2+ / TLS 1.3** and disable legacy TLS 1.0/1.1, SSLv3, and SHA-1 cipher suites.
2. **Adopt RadSec (RADIUS over TLS)** with mutual certificate authentication instead of legacy UDP RADIUS with weak MD5-based shared secrets.
3. **Prepare PKI for larger PQC certificates**: Audit EAP-TLS framed-MTU settings on NADs (Catalyst IOS-XE switches/WLCs) and ISE so larger certificate chains (including future ML-DSA chains) do not fail fragmentation.
4. **Automate certificate rotation**: Transition manual certificate renewals toward SCEP/EST/ACME workflows to achieve crypto-agility ahead of FIPS 204 (ML-DSA).
5. **Alignment check**: Check exact ISE 3.x release notes via `support-matrix-mcp` before enabling FIPS mode or claiming native ML-KEM/ML-DSA support.

## Read-Only Readiness Checks
- Check ISE version and installed patches (`show version`, `show application version ise`).
- Review system certificates and signature algorithms (flag SHA-1 / RSA-2048 expiring after transition milestones).
- Confirm TLS protocol versions and RadSec configuration for NAD connections.
