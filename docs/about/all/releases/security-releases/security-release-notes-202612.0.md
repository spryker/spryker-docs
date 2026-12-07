---
title: Security release notes 202612.0
description: Security updates released for version 202612.0
last_updated: Dec 7, 2026
template: concept-topic-template
---

This document describes the security improvements that have been recently released.

For additional support with this content, [contact our support](https://support.spryker.com/). If you found a new security vulnerability, contact us at [security@spryker.com](mailto:security@spryker.com).

## Request limits and CAPTCHA for password reset

This is a security improvement, not a fix for a vulnerability.

The password reset forms of the Storefront, Back Office, and Merchant Portal, and the password reset endpoints of the Storefront API and Glue REST API, sent a password reset email for every request. An automated script could send any number of requests for one email address, for example, to flood the mailbox of the account owner with reset emails. The password reset forms also had no CAPTCHA to slow down automated requests.

The improvement adds the same kind of protection to password reset that the [brute-force protection of the login](/docs/about/all/releases/security-releases/security-release-notes-202611.0.html#brute-force-attacks-on-login) adds to the login forms:

- **Request limit per email address:** Password reset requests are counted per email address, from any IP address, including requests for an email address without an account. After the limit is reached, no reset email is sent until the counting window ends. The Storefront, Back Office, and Merchant Portal forms show the `Too many password reset requests. Please try again later.` message, and the APIs respond with the `429 Too Many Requests` HTTP status and the `428` error code. By default, one email address can make 3 requests in 15 minutes. You can change the limits in the Back Office, in **Configuration** > **Security** > **Password Reset**.
- **CAPTCHA on the password reset forms:** If you installed the CAPTCHA feature, the password reset forms of the Storefront, Back Office, and Merchant Portal require a CAPTCHA for every request while the **Enable CAPTCHA** setting is on. This applies in both CAPTCHA modes.

For details about the settings and their behavior, see [Password Management overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/password-management-overview.html#password-reset-protection).

### Apply the improvement

To add the CAPTCHA to the password reset forms, you need the CAPTCHA feature with a CAPTCHA provider. If you have not installed them, see [Install the CAPTCHA feature](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-the-captcha-feature.html). The request limits work without the CAPTCHA feature.

1. Update the modules:

```bash
composer update spryker/captcha:"^1.1.0" spryker/customer:"^7.92.0" spryker/customers-rest-api:"^1.38.0" spryker/security-gui:"^2.13.0" spryker/security-gui-extension:"^1.7.0" spryker/security-merchant-portal-gui:"^4.10.0" spryker/security-merchant-portal-gui-extension:"^1.7.0" spryker-shop/customer-page:"^2.94.0" spryker-shop/customer-page-extension:"^1.11.0" spryker/security-blocker-backoffice:"^1.1.1" spryker/security-blocker-storefront-customer:"^1.1.1"
```

If you have not installed `spryker/captcha`, leave it out of the command.

2. Register the new settings of the **Password Reset** tab:

```bash
console configuration:sync
```

3. Add the translation of the Storefront message:

**data/import/common/common/glossary.csv**

```csv
customer.password.recovery.limit_reached,"Too many password reset requests. Please try again later.",en_US
customer.password.recovery.limit_reached,"Zu viele Anfragen zum Zurücksetzen des Passworts. Bitte versuchen Sie es später erneut.",de_DE
```

Import the glossary:

```bash
console data:import glossary
```

4. If you installed the CAPTCHA feature, register the CAPTCHA plugins of the password reset forms as described in [Install the CAPTCHA feature](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-the-captcha-feature.html#set-up-the-password-reset-forms).

5. Review the request limits in the Back Office, in **Configuration** > **Security** > **Password Reset**. The limit of the Back Office and Merchant Portal password reset forms applies only while the security blocker of the application is enabled: `SecurityGuiConfig::IS_BACKOFFICE_USER_SECURITY_BLOCKER_ENABLED` for the Back Office and `SecurityMerchantPortalGuiConfig::MERCHANT_PORTAL_SECURITY_BLOCKER_ENABLED` for the Merchant Portal. To enable them, see [Security release notes 202312.0](/docs/about/all/releases/security-releases/security-release-notes-202312.0.html).

{% info_block warningBox "Verification" %}

1. On the Storefront, request a password reset for one email address 4 times within 15 minutes. Make sure that the first 3 requests send a reset email and that the 4th request shows the `Too many password reset requests. Please try again later.` message.
2. Repeat the previous step on the Back Office and Merchant Portal password reset pages.
3. If you installed the CAPTCHA feature, in the Back Office, go to **Configuration** > **Security** > **CAPTCHA** and switch on **Enable CAPTCHA**. Make sure that the password reset forms of the Storefront, Back Office, and Merchant Portal show the CAPTCHA widget, and that a request without a CAPTCHA solution does not send a reset email.

{% endinfo_block %}
