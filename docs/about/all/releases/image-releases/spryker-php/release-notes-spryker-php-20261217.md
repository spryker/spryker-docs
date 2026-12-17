---
title: Release notes for spryker-php 20261217
description: This document describes the changes that have been recently released.
last_updated: December 17, 2026
template: concept-topic-template
publish_date: "2026-12-17"
---

This document describes the changes that have been recently released.
For additional support with this content, contact our support.
If you found a new security vulnerability, contact us at **security@spryker.com**.

---

## Release notes for spryker-php 20261217

**Improvements**:


- Updated PHP to 8.2.37, 8.3.38, 8.4.29, and 8.5.14 in the Alpine 3.24 and Debian bookworm images.
- Moved the stable tags `spryker/php:latest`, `spryker/php:8.2`, `spryker/php:8.3`, and `spryker/php:8.4` from Alpine 3.23 to Alpine 3.24. The official PHP images no longer support Alpine 3.23, so new PHP versions, including security fixes, aren't available for it. The `spryker/php:8.5` tag already uses Alpine 3.24.
- When a tag that ends with `-alpine3.23`, switch to a stable tag, for example, `spryker/php:8.4`, or to a tag that ends with `-alpine3.24` or `-debian`, for example, `spryker/php:8.4-alpine3.24`. The `-alpine3.23` tags stay on the previous PHP versions and don't receive these security fixes.

### Security fixes

This release includes the PHP security releases of December 17, 2026, which fix the following vulnerabilities in the updated images:

| CVE | Component | Vulnerability | Severity |
|:----|:----------|:--------------|:---------|
| CVE-2026-151070 | MySQLnd | MySQL string escaping bypass with the gb18030 charset can lead to SQL injection | Critical |
| CVE-2026-128988 | Standard | Shell escaping bypass with legacy charsets can lead to command injection | Critical |
| CVE-2026-150691 | OPcache | JIT memory corruption after a process is terminated during a compilation | Critical |
| CVE-2024-8928 | Core | Temporary files left behind by aborted requests can fill the disk | High |
| CVE-2026-150739 | Date | Unbounded loop in `DateTimeZone::getTransitions()` can lead to denial of service | High |
| CVE-2026-150387 | PHP-FPM | XSS in the sample status page through status values inserted as HTML | Medium |
| CVE-2026-151083 | MySQLnd | Over-reads in greeting and column definition packets | Medium |
| CVE-2026-150690 | OPcache | Shared cache type confusion can crash PHP workers | Medium |
| CVE-2026-150728 | Session | Session files handler leaks path existence in strict mode | Medium |
| CVE-2026-151055 | SOAP | WSDL schema attribute that refers to itself can crash PHP | Medium |
| CVE-2026-151056 | SOAP | WSDL schema group references resolved without a depth limit can crash PHP | Medium |

The same PHP releases also fix CVE-2026-151113 and CVE-2026-150630 in the Apache module, CVE-2026-151112 in PDO Firebird, and CVE-2026-150185 in thread-safe PHP builds. These fixes don't apply to the images, which don't include the Apache module or PDO Firebird and use non-thread-safe PHP builds.

For details, see the [PHP 8 changelog](https://www.php.net/ChangeLog-8.php).
