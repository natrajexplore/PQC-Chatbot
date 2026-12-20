---
title: PQC Fundamentals from Scratch
level: scratch
standard: NIST FIPS 203, FIPS 204, FIPS 205
source_id: pqc-curriculum-scratch-01
vendor: all
product: general
os_version: all
---

# Post-Quantum Cryptography (PQC) from Scratch

## What is Q-Day and Harvest Now, Decrypt Later (HNDL)?
Public-key cryptography used across VPNs, TLS, SSH, and certificates (RSA, ECDH, ECDSA, Diffie-Hellman) relies on math problems that a sufficiently large cryptographically relevant quantum computer (CRQC) can break efficiently using Shor's algorithm. The date such a computer becomes practical is often called **Q-Day**.

Even before Q-Day arrives, attackers can capture encrypted network traffic today and store it until future quantum computers can break the key exchange and decrypt it. This threat is known as **Harvest Now, Decrypt Later (HNDL)**.

## What about Symmetric Crypto (AES and SHA)?
Symmetric algorithms like **AES-256** and hash functions like **SHA-384 / SHA-512** are far more resistant to quantum attacks. Grover's algorithm effectively halves symmetric key strength, meaning AES-256 still provides roughly 128 bits of quantum security. Moving from AES-128 to AES-256 and SHA-256 to SHA-384 is an immediate low-risk readiness step.

## The Core NIST PQC Standards
- **FIPS 203 (ML-KEM, formerly CRYSTALS-Kyber)**: Key Encapsulation Mechanism used to establish shared secret keys (replaces ECDH/DH/RSA key exchange). Common security tiers: ML-KEM-512, ML-KEM-768, ML-KEM-1024.
- **FIPS 204 (ML-DSA, formerly CRYSTALS-Dilithium)**: Lattice-based digital signature algorithm for authentication and certificates (replaces RSA/ECDSA signatures).
- **FIPS 205 (SLH-DSA, formerly SPHINCS+)**: Stateless hash-based digital signature algorithm providing algorithmic diversity as a conservative backup to lattice schemes.

## Recommended Next Step
Once you recognize why HNDL matters and what FIPS 203/204/205 replace, move to **Intermediate** to learn about crypto-agility, hybrid key exchange, and CNSA 2.0 timelines.
