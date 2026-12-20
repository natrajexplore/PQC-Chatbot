---
title: PQC Myths vs. Reality — What Breaks and What Stays Safe
level: scratch
standard: NIST FIPS 203, FIPS 204, FIPS 205, NIST IR 8547
source_id: pqc-curriculum-myths-01
vendor: all
product: general
os_version: all
---

# PQC Myths vs. Reality

## What Quantum Computers Actually Break
A sufficiently large, fault-tolerant **cryptographically relevant quantum computer (CRQC)** running **Shor's algorithm** breaks classical **public-key (asymmetric)** cryptography:
- **RSA** (used for key exchange, TLS certificates, SSH host keys, and code signing)
- **Elliptic Curve Cryptography (ECC)** — including **ECDH** and **ECDSA**
- **Finite-field Diffie-Hellman (DH)** and **DSA**

In plain English, anything that relies on integer factorization or discrete logarithms to share a secret or prove identity across a network must eventually be replaced.

## What Stays Largely Safe (Symmetric Crypto and Hashes)
Quantum computers do **not** break all encryption equally. **Grover's algorithm** provides only a quadratic speedup against brute-force search—roughly halving effective key length:
- **AES-256** stays strong (reduced from 256-bit classical security to ~128-bit quantum security).
- **AES-128** drops toward ~64-bit quantum security and should be upgraded to AES-256.
- **SHA-384 and SHA-512** remain well-suited for post-quantum collision and preimage resistance.

## Common Post-Quantum Cryptography Myths

### Myth: PQC requires a quantum computer to run
**Reality:** Post-quantum cryptography (ML-KEM, ML-DSA, SLH-DSA) runs entirely on **today's classical CPUs, servers, and network appliances**. It uses mathematical problems (such as structured lattices and stateless hashes) believed to be hard for both classical and quantum computers.

### Myth: Quantum computers can break encrypted traffic right now
**Reality:** Current noisy quantum processors cannot break RSA-2048 or ECC today. The urgent risk is **Harvest Now, Decrypt Later (HNDL)**—long-lived sensitive data captured today could be decrypted years later once a CRQC exists.

### Myth: Switching to AES-256 makes a system quantum-safe by itself
**Reality:** AES-256 protects the bulk data stream, *not* the handshake that exchanges the AES key. If the session key is negotiated with classical RSA or ECDH, an attacker with a future CRQC can break the handshake, recover the AES key, and decrypt the traffic.

### Myth: We have to wait for quantum computers before starting migration
**Reality:** Large-scale cryptographic migrations take years. Inventorying algorithms, removing legacy ciphers (SHA-1, MD5, 3DES, IKEv1), building crypto-agility, and adopting hybrid key exchange can start immediately without waiting for Q-Day.
