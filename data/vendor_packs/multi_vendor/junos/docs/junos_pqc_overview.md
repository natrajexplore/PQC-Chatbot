---
title: Juniper Junos PQC Transition Guide (IPsec & IKEv2)
level: intermediate
standard: RFC 8784, CNSA 2.0
source_id: juniper-junos-pqc-01
vendor: juniper
product: junos
os_version: "23.x-24.x"
---

# Juniper Junos PQC Transition Guide

- Enforce IKEv2 with `aes-256-gcm` / `aes-256-cbc`, `sha-384`, and `group20` / `group21`.
- Deprecate `ikev1`, `sha1`, `md5`, `3des`, and `group2`/`group5`/`group14`.
- Check exact Junos OS release notes via `support-matrix-mcp` for RFC 8784 PPK and hybrid ML-KEM support before rollout.
