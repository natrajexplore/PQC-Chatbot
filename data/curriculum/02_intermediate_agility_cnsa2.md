---
title: Crypto-Agility, Hybrid Mode, and CNSA 2.0
level: intermediate
standard: CNSA 2.0, RFC 8784, RFC 9370
source_id: pqc-curriculum-intermediate-01
vendor: all
product: general
os_version: all
---

# Crypto-Agility, Hybrid Mode, and CNSA 2.0

## Why Crypto-Agility Matters
Hard-coding a single cryptographic algorithm into network policies, certificates, or IPsec proposals makes emergency transitions painful. **Crypto-agility** means maintaining an accurate cryptographic inventory (devices, OS versions, ciphers, certificate authorities, key lifetimes) and designing policies so algorithms and key sizes can be upgraded without re-architecting the network.

## Hybrid Post-Quantum Key Exchange
During the transition period, enterprises and standards bodies recommend **hybrid mode**: combining a proven classical key exchange (such as ECDH P-384 or Curve25519) with a post-quantum mechanism (such as ML-KEM-768 / ML-KEM-1024 or a pre-shared quantum-resistant key). An attacker must break **both** components to recover the session key.

- **RFC 8784**: Mixing Preshared Keys (PPK) in IKEv2 for post-quantum resistance on existing IPsec deployments.
- **RFC 9370**: Multiple Key Exchanges in IKEv2 (enabling native hybrid classical + ML-KEM exchanges as vendors ship support).

## CNSA 2.0 Highlights for Network Engineers
NSA's Commercial National Security Algorithm Suite 2.0 (CNSA 2.0) sets target algorithms for National Security Systems and serves as a widely referenced benchmark:
- **Symmetric encryption**: AES-256
- **Hashing**: SHA-384 (or SHA-512)
- **Key establishment**: ML-KEM-1024
- **Digital signatures**: ML-DSA-87 (and LMS/XMSS for firmware/software signing)
- **Deprecated baselines**: RSA-2048, SHA-1, MD5, 3DES, DES, DH groups 1/2/5/14, and IKEv1.

## Practical Transition Order
1. Inventory all IOS-XE routers, ISE nodes, firewalls, PKI CAs, and VPN peers.
2. Eliminate broken/legacy crypto immediately (SHA-1, MD5, 3DES, IKEv1, weak DH groups).
3. Upgrade to AES-256 + SHA-384 + ECDH Group 19/20/21 + TLS 1.3 where supported.
4. Enable IKEv2 RFC 8784 PPK on high-sensitivity site-to-site IPsec tunnels as an interim HNDL mitigation while tracking vendor ML-KEM roadmaps.
