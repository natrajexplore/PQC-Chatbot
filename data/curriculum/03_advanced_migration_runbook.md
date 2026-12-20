---
title: Advanced PQC Network Migration Runbook and Protocol Mechanics
level: advanced
standard: RFC 8784, RFC 9370, NIST FIPS 203, FIPS 204
source_id: pqc-curriculum-advanced-01
vendor: all
product: general
os_version: all
---

# Advanced PQC Migration Runbook

## IKEv2 Key Exchange Transition Mechanics
1. **RFC 8784 (PPK)**: Adds a `USE_PPK` notify payload during `IKE_SA_INIT` and mixes a high-entropy PPK into `SKEYSEED` calculations during `IKE_AUTH`. Because the PPK is symmetric and mixed outside the classical DH secret, passive HNDL capture of `IKE_SA_INIT` cannot decrypt child SAs even if Shor's algorithm later breaks ECDH.
   - Operational caveat: Key rotation and distribution (out-of-band or QKD) must be automated; mismatch causes tunnel negotiation failure unless `ppk optional` is used during phased rollout.
2. **RFC 9370 (Multiple Key Exchanges)**: Introduces `IKE_INTERMEDIATE` exchanges so large PQ public keys/ciphertexts (e.g., ML-KEM-768/1024) can be exchanged without breaking UDP 500/4500 MTU limits (TCP encapsulation or IKEv2 fragmentation is strongly recommended).

## Packet Size, Fragmentation, and MTU Considerations
Post-quantum public keys and signatures are significantly larger than ECDSA/ECDH:
- **ML-KEM-768** public key: 1,184 bytes; ciphertext: 1,088 bytes.
- **ML-KEM-1024** public key: 1,568 bytes; ciphertext: 1,568 bytes.
- **ML-DSA-65** signature: 3,309 bytes.

Always validate:
- IKEv2 fragmentation enabled on both tunnel peers.
- Path MTU / DF-bit behavior across WAN and firewall inspection boundaries.
- TLS 1.3 handshake buffer limits and EAP-TLS framed-MTU settings in RADIUS/NAC paths (especially with Cisco ISE).

## Phased Rollout Checklist
1. Baseline crypto inventory and OS release check via `support-matrix-mcp`.
2. Remediate all deprecated ciphers and confirm AES-256-GCM / SHA-384 / DH group 20 or 21.
3. Stage RFC 8784 PPK in `optional` mode on pilot tunnels, monitor `show crypto ikev2 sa detailed`, then switch to `required`.
4. Audit PKI hierarchy and SCEP/EST/ACME certificate automation ahead of ML-DSA certificate rollout.
5. Re-run `config-audit-mcp` after every template change before production cutover.
