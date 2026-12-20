---
title: Fortinet FortiOS PQC Transition Overview
level: intermediate
standard: RFC 8784, CNSA 2.0
source_id: fortinet-fortios-pqc-01
vendor: fortinet
product: fortios
os_version: "7.x"
---

# Fortinet FortiOS PQC Transition Overview

- Migrate IPsec Phase 1/2 to IKEv2 with `aes256gcm`, `prfsha384`, and `dhgrp 20 21`.
- Evaluate RFC 8784 PPK (`set ppk enable`) on supported FortiOS 7.x releases and disable legacy DH groups (`1`, `2`, `5`, `14`).
