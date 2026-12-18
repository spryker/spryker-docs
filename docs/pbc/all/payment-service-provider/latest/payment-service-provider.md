---
title: Payment Service Provider
description: Learn about the different types of payment methods that you can configure for your store using the Spryker Payment Service Provider module.
last_updated: Dec 1, 2026
template: concept-topic-template
redirect_from:
  - /docs/pbc/all/payment-service-providers/psp.html
  - /docs/pbc/all/payment-service-provider/202311.0/third-party-integrations/payment-service-provider-integrations.html
  - /docs/dg/dev/acp/app-composition-platform.html
  - /docs/dg/dev/acp/acp-security-assessment.html
  - /docs/dg/dev/acp/acp-security-tips.html
  - /docs/dg/dev/acp/install-prerequisites-and-enable-acp.html
  - /docs/dg/dev/acp/receive-acp-messages.html
  - /docs/dg/dev/acp/integrate-acp-payment-apps-with-spryker-oms-configuration.html
  - /docs/dg/dev/acp/retaining-acp-apps-when-running-destructive-deployments.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/apis-and-flows-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/asynchronous-api-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/configure-and-disconnect-flows-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/headless-express-checkout-payment-flow-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/headless-payment-flow-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/hosted-payment-page-flow-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/oms-payment-flow-for-payment-service-providers.html
  - /docs/dg/dev/acp/apis-and-flows-for-payment-service-providers/synchronous-api-for-payment-service-providers.html
  - /docs/aop/user/intro-to-acp/acp-overview.html
  - /docs/acp/user/intro-to-acp/acp-overview.html
  - /docs/dg/dev/acp/acp-overview.html
  - /docs/acp/user/app-composition-platform-overview
  - /docs/dg/dev/acp/app-composition-platform-overview
  - /docs/acp/user/intro-to-acp/aop-security-assessment.html
  - /docs/dg/dev/acp/aop-security-assessment.html
  - /docs/acp/user/intro-to-acp/acp-security-tips.html
  - /docs/aop/user/intro-to-acp/acp-installation.html
  - /docs/acp/user/app-composition-platform-installation.html
  - /docs/dg/dev/acp/app-composition-platform-installation.html
  - /docs/dg/dev/acp/sccos-dependencies-required-for-the-acp.html
  - /docs/acp/user/receive-acp-messages.html
  - /docs/acp/user/acp-payment-oms-guides.html
  - /docs/dg/dev/acp/apis-and-overview-diagrams-for-payment-service-providers.html
---

{% info_block infoBox "PCI DSS Compliance Responsibility Disclaimer" %}

The Payment Service Provider integration templates provided by Spryker are provided as reference implementations only. When processing, storing, or transmitting cardholder data, your organization acts as the merchant of record under Payment Card Industry Data Security Standard (PCI DSS) guidelines. As a merchant, you are solely responsible for:

- Identifying your specific PCI DSS compliance scope and merchant level.
- Selecting and completing the appropriate Self-Assessment Questionnaire (SAQ) or undergoing a formal Audit/Report on Compliance (ROC).
- Implementing, maintaining, and monitoring all administrative, physical, and technical controls required by PCI DSS within your overall environment.

Spryker provides software products and managed infrastructure services. Spryker designs and implements technical controls specifically related to the Spryker software product and the Spryker Cloud Commerce OS to help satisfy applicable technical PCI DSS requirements. However, using Spryker products or provided integration templates does not automatically render your platform PCI DSS compliant, nor does it relieve you of your independent compliance obligations.

{% endinfo_block %}

The *Payment Service Provider* PBC enables different kinds of payment methods, like credit cards of gift cards, to be used by customers. You can configure multiple payment methods to be available in your shop. The variety of third-party payment solutions let you find the best payment methods for your business requirements.

The capability consists of a base shop and the marketplace addon. The base shop features are needed for running a regular shop in which your company is the only entity fulfilling orders. To run a marketplace, the features from both the base shop and the marketplace addon are required.

Spryker offers the following Payment Service Providers (PSP) integrations:

| NAME                                                                                                                                                       | MARKETPLACE COMPATIBLE |
|------------------------------------------------------------------------------------------------------------------------------------------------------------| --- |
| Spryker Pay                                                                                                                                                | Yes |
| [Adyen](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/adyen/adyen.html)                                                 | No |
| [After Pay](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/afterpay/afterpay.html)                                       | No |
| [Braintree](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/braintree/braintree.html)                                     | No |
| [Crefo Pay](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/crefopay/crefopay.html)                                       | No |
| [Computop](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/computop/computop.html)                                        | No |
| [Easycredit](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/ratenkauf-by-easycredit/ratenkauf-by-easycredit.html)        | No |
| Optile                                                                                                                                                     | No |
| [Payone](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/payone/payone.html)                                              | No |
| [Ratepay](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/ratepay/ratepay.html)                                           | No |
| [Unzer](/docs/pbc/all/payment-service-provider/latest/base-shop/third-party-integrations/unzer/unzer.html)                                                 | Yes |

## Custom PSP integrations

If your payment provider does not have an existing Spryker integration, you can use the [PSP Integration Template](/docs/integrations/custom-building-integrations/psp-integration-template.html) to develop a custom PSP connection. The template provides a complete module structure, database schema, Order Management System (OMS) configuration, and integration points required for a PSP module. This allows you to focus on implementing provider-specific API communication and business logic rather than building the module architecture from scratch.
