---
title: PQC Standards and Transition Timelines
level: intermediate
standard: NIST FIPS 203, FIPS 204, FIPS 205, Draft FIPS 206, NIST IR 8547, CNSA 2.0
source_id: pqc-curriculum-timeline-01
vendor: all
product: general
os_version: all
---

# PQC Standards and Transition Timelines

*Last reviewed: December 2026. Always verify current regulatory dates directly against NIST, NSA, and CISA publications.*

## Finalized vs. Draft NIST PQC Standards
- **Finalized (August 2024):**
  - **FIPS 203 — ML-KEM** (key encapsulation, replacing RSA/ECDH/DH key exchange).
  - **FIPS 204 — ML-DSA** (lattice-based digital signatures, replacing RSA/ECDSA signatures).
  - **FIPS 205 — SLH-DSA** (stateless hash-based signatures, providing algorithmic diversity as a backup).
- **Draft / Upcoming:**
  - **Draft FIPS 206 — FN-DSA** (derived from Falcon; smaller signatures for constrained protocols).
  - **Additional backup KEM evaluations**: NIST continues evaluating non-lattice alternatives (e.g., code-based **HQC**) for long-term diversity.

## NIST Transition Milestones (NIST IR 8547)
- **2024**: Final PQC standards (FIPS 203, 204, 205) published; organizations begin cryptographic inventory and planning.
- **2030**: Target deprecation of classical quantum-vulnerable public-key algorithms (e.g., RSA-2048, 112-bit security curves/DH) for new federal transitions.
- **2035**: Target disallowance of quantum-vulnerable public-key algorithms across federal systems, completing migration to PQC.

## NSA CNSA 2.0 Transition Targets (National Security Systems)
NSA's Commercial National Security Algorithm Suite 2.0 sets phased targets (with **AES-256**, **SHA-384/512**, **ML-KEM-1024**, **ML-DSA-87**, and **LMS/XMSS** for software/firmware signing):
- **2025**: Software and firmware signing begins supporting and preferring CNSA 2.0 algorithms.
- **2026–2027**: Browsers, servers, and networking equipment begin supporting CNSA 2.0; new acquisitions increasingly require compliance.
- **2030**: Legacy/non-CNSA 2.0 algorithms phased out for software/firmware signing and browsers/servers/networking equipment transitions accelerate.
- **2033**: Full transition target for National Security Systems to operate exclusively on CNSA 2.0 algorithms (check NSA updates for domain-specific extensions).

## CISA / Cross-Agency Readiness Guidance
CISA encourages enterprises (including private sector critical infrastructure) to treat these milestones as planning anchors rather than hard wait dates:
1. Establish a **Cryptographic Bill of Materials (CBOM)** and quantum-readiness roadmap now.
2. Prioritize systems protecting data whose confidentiality lifetime extends past **2030–2035** (HNDL risk).
3. Ask vendors for explicit PQC roadmaps, hybrid support, and FIPS validation timelines during procurement and renewals.
