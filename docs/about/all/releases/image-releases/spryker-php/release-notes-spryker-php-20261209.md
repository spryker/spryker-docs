---
title: Release notes for spryker-php 20261209
description: This document describes the changes that have been recently released.
last_updated: December 09, 2026
template: concept-topic-template
publish_date: "2026-12-09"
---

This document describes the changes that have been recently released.
For additional support with this content, contact our support.
If you found a new security vulnerability, contact us at **security@spryker.com**.

---

## Release notes for spryker-php 20261209

**Improvements**:


- Updated Composer to 2.11.3 in the Alpine 3.23, Alpine 3.24, and Debian bookworm images.

### Security fixes \n
This release fixes the following vulnerabilities. The images rebuilt on 8 December 2026 ship OpenSSL 3.5.10 and updated BusyBox packages on Alpine 3.23 and Alpine 3.24, and libtiff 4.5.0-6+deb12u5 on Debian bookworm. Composer 2.11.3 is included in all images.

| CVE | Fixed in | Images | Vulnerability | Severity |
|:----|:---------|:-------|:--------------|:---------|
| CVE-2026-52490 | libtiff 4.5.0-6+deb12u5 | Debian bookworm | Integer overflow in the `tiffcrop` subdivision count can lead to out-of-bounds access and code execution | Critical |
| GHSA-374h-4mh9-7rpm | Composer 2.11.3 | All | Code execution when Composer runs in a project whose `composer.json` and vendor directory were prepared by an attacker (bypass of the CVE-2024-24821 fix) | High |
| CVE-2026-107493 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | Use-after-free in `PEM_X509_INFO_read_bio_ex()` after a failed read can cause a crash or memory corruption | High |
| CVE-2026-107494 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | Unlimited QUIC RETIRE_CONNECTION_ID frames can exhaust memory (incomplete fix for CVE-2026-84784) | High |
| CVE-2026-121482 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | Crafted CMS or PKCS#7 SignedData messages can exhaust CPU when CRL checking is enabled | High |
| CVE-2026-124709 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | A QUIC client can exhaust server memory by repeatedly opening and resetting streams | High |
| CVE-2026-84786 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | NULL pointer dereference crash in DANE-enabled TLS clients | High |
| CVE-2026-140044 | BusyBox 1.37.0-r31 (Alpine 3.23), 1.37.0-r32 (Alpine 3.24) | Alpine 3.23, 3.24 | httpd started through OpenRC runs as root and serves files from `/` when `HTTPD_OPTS` is unset | High |
| CVE-2026-12912 | libtiff 4.5.0-6+deb12u5 | Debian bookworm | Heap-based buffer overflow when decoding crafted PixarLog-compressed images | High |
| CVE-2026-84785 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | Out-of-order QUIC STREAM fragments can exhaust server memory | Medium |
| CVE-2026-18495 | libtiff 4.5.0-6+deb12u5 | Debian bookworm | Heap-based buffer overflow in `tiff2pdf` caused by truncated StripByteCounts values in crafted BigTIFF files | Medium |
| CVE-2024-13978 | libtiff 4.5.0-6+deb12u5 | Debian bookworm | NULL pointer dereference in `tiff2pdf` on invalid tile width or length | Low |
| CVE-2026-120666 | OpenSSL 3.5.10 | Alpine 3.23, 3.24 | With AES-SIV, additional authenticated data passed after the plaintext is not authenticated | Not yet rated |
