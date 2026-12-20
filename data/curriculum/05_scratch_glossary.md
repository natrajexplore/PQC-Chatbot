---
title: Post-Quantum Cryptography (PQC) Glossary
level: scratch
standard: NIST FIPS 203, FIPS 204, FIPS 205, CNSA 2.0
source_id: pqc-curriculum-glossary-01
vendor: all
product: general
os_version: all
---

# Post-Quantum Cryptography Glossary

### Q-Day
The projected point in time when a fault-tolerant quantum computer becomes capable of breaking widely deployed classical public-key algorithms such as RSA-2048 and ECC.

### CRQC (Cryptographically Relevant Quantum Computer)
A large, error-corrected quantum computer powerful enough to execute Shor's algorithm against real-world public-key cryptography.

### HNDL (Harvest Now, Decrypt Later)
A threat model in which adversaries record encrypted traffic today and store it for years, intending to decrypt it retroactively once a CRQC becomes available.

### KEM (Key-Encapsulation Mechanism)
A public-key primitive used to securely generate and transmit a shared symmetric session key between two parties, replacing classical Diffie-Hellman or RSA key transport.

### ML-KEM (FIPS 203)
Module-Lattice-Based Key-Encapsulation Mechanism (formerly CRYSTALS-Kyber). The primary NIST standard for quantum-resistant key establishment, standardized in 512, 768, and 1024 parameter sets.

### ML-DSA (FIPS 204)
Module-Lattice-Based Digital Signature Algorithm (formerly CRYSTALS-Dilithium). The primary NIST standard for quantum-resistant digital signatures, certificates, and authentication.

### SLH-DSA (FIPS 205)
Stateless Hash-Based Digital Signature Algorithm (formerly SPHINCS+). A conservative NIST backup signature standard that relies solely on cryptographic hash functions rather than lattice math.

### FN-DSA (Draft FIPS 206)
FFT over NTRU-Lattice-Based Digital Signature Algorithm (derived from Falcon). A draft/upcoming NIST signature standard offering smaller signatures than ML-DSA for constrained bandwidth use cases.

### Crypto-Agility
The architectural ability to discover, swap, upgrade, or deprecate cryptographic algorithms, keys, and protocols rapidly without major application or network redesign.

### Hybrid Mode
A transition strategy that combines a proven classical algorithm (e.g., ECDH P-384 or X25519) with a post-quantum mechanism (e.g., ML-KEM-768/1024) so an attacker must break both to recover the secret.

### PPK (Post-Quantum Preshared Key)
A high-entropy symmetric preshared key mixed into IKEv2 key derivation under RFC 8784 to protect IPsec tunnels against passive HNDL attacks before native hybrid ML-KEM support is deployed everywhere.

### CNSA 2.0
NSA's Commercial National Security Algorithm Suite 2.0, specifying quantum-resistant algorithms (AES-256, SHA-384/512, ML-KEM-1024, ML-DSA-87, LMS/XMSS) and transition targets for National Security Systems.

### CBOM (Cryptographic Bill of Materials)
A structured, machine-readable inventory of cryptographic assets, libraries, algorithms, key sizes, certificates, protocols, and locations used across an organization's software and infrastructure.
