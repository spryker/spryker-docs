---
title: Release notes for spryker-rabbitmq 20261210
description: This document describes the changes that have been recently released.
last_updated: December 10, 2026
template: concept-topic-template
publish_date: "2026-12-10"
---

This document describes the changes that have been recently released.
For additional support with this content, contact our support.
If you found a new security vulnerability, contact us at **security@spryker.com**.

---

## Release notes for spryker-rabbitmq 20261210

**Improvements**:


- Adds SSO (OAuth 2.0 / OpenID Connect) images for RabbitMQ 4.1 and 4.2, and new RabbitMQ 4.3 and 4.4 images.

**New tags** (all built for `linux/amd64` and `linux/arm64`)

| RabbitMQ    | Without SSO                      | With SSO                                     |
|:------------|:---------------------------------|:---------------------------------------------|
| 4.1         | existing tags                    | `4.1-sso`, `4.1-sso-amqp1`, `4.1-sso-shovel` |
| 4.2         | existing tags                    | `4.2-sso`, `4.2-sso-amqp1`, `4.2-sso-shovel` |
| 4.3 (4.3.8) | `4.3`, `4.3-amqp1`, `4.3-shovel` | `4.3-sso`, `4.3-sso-amqp1`, `4.3-sso-shovel` |
| 4.4 (4.4.1) | `4.4`, `4.4-amqp1`, `4.4-shovel` | `4.4-sso`, `4.4-sso-amqp1`, `4.4-sso-shovel` |

**SSO images**
- OAuth 2.0 is added as a second authentication backend. Internal users, such as the ones applications and CLI tools use, keep working.
- Configured with `RABBITMQ_OIDC_PROVIDER_URL` and `RABBITMQ_OIDC_CLIENT_ID`. `ENABLE_OAUTH_CONFIG=false` turns SSO off.
- Identity provider client roles map to RabbitMQ permissions: `rmq_viewer` (read), `rmq_developer` (read and write), `rmq_admin` (administrator).

### Version release notes


- 4.1.8: [https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.1.8](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.1.8)
- 4.2.9: [https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.2.9](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.2.9)
- 4.3.0 (breaking changes): [https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.3.0](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.3.0)
- 4.3.8: [https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.3.8](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.3.8)
- 4.4.0 (breaking changes): [https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.4.0](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.4.0)
- 4.4.1: [https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.4.1](https://github.com/rabbitmq/rabbitmq-server/releases/tag/v4.4.1)

