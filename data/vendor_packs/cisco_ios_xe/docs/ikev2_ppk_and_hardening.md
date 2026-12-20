---
title: Cisco IOS-XE IKEv2 Post-Quantum Preshared Keys (RFC 8784) and Hardening
level: advanced
standard: RFC 8784, CNSA 2.0
source_id: cisco-iosxe-ikev2-ppk-01
vendor: cisco
product: ios-xe
os_version: "17.x"
---

# Cisco IOS-XE Post-Quantum Cryptography & IPsec Hardening

## Overview
On Cisco IOS-XE, the primary production-ready post-quantum mitigation for site-to-site IPsec VPNs is **RFC 8784 Post-Quantum Preshared Keys (PPK)** combined with strong classical cryptography (**AES-256 / AES-GCM-256**, **SHA-384 / SHA-512**, and **DH Group 20 (ECP-384) or Group 21 (ECP-521)**). This mitigates Harvest Now, Decrypt Later (HNDL) attacks against IKEv2 tunnels.

Native ML-KEM (FIPS 203) / RFC 9370 multiple key exchange support depends on the specific IOS-XE release train and platform; always verify the exact release in `support-matrix-mcp` and official Cisco release notes before deploying.

## Baseline Hardened IKEv2 Proposal & Policy (IOS-XE 17.x)
```ios
crypto ikev2 proposal PQC-READY-PROP
 encryption aes-gcm-256
 prf sha384
 group 20
!
crypto ikev2 policy PQC-READY-POL
 proposal PQC-READY-PROP
!
crypto ipsec transform-set TS-AES256-GCM esp-gcm 256
 mode tunnel
!
crypto ikev2 fragmentation
```

## RFC 8784 PPK Integration Concepts
- Configure PPK material in the IKEv2 keyring/profile only on IOS-XE releases verified to support RFC 8784 PPK.
- Use high-entropy symmetric keys (minimum 256 bits) distributed out-of-band or via QKD integration (e.g., ETSI QKD 014).
- Stage migration in optional mode before enforcing mandatory PPK on production peers.
- Avoid legacy `ikev1`, `sha1`, `md5`, `3des`, `des`, and DH groups `1`, `2`, `5`, `14`.

## Verification Commands (Read-Only)
- `show version`
- `show crypto ikev2 sa detailed`
- `show crypto ikev2 proposal`
- `show crypto ipsec sa`
- `show crypto pki certificates`
