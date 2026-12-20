---
title: Palo Alto PAN-OS PQC Readiness Overview
level: intermediate
standard: CNSA 2.0, NIST FIPS 203
source_id: paloalto-panos-pqc-01
vendor: paloalto
product: pan-os
os_version: "11.x"
---

# Palo Alto Networks PAN-OS PQC Readiness

- Upgrade IKEv2 crypto profiles to `aes-256-gcm` / `aes-256-cbc`, `sha384`, and `group20` / `group21`.
- Enforce TLS 1.3 for management and GlobalProtect where supported.
- Confirm exact PAN-OS 11.x/12.x release support for hybrid PQ key exchange in `support-matrix-mcp`.
