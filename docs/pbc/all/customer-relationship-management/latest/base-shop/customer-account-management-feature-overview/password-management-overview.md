---
title: Password Management overview
description: Learn how to manage passwords within the Spryker Back office with this overview guide.
last_updated: Dec 7, 2026
template: concept-topic-template
originalLink: https://documentation.spryker.com/2021080/docs/password-management-overview
originalArticleId: 5319cfcb-db06-4238-9f68-c473289b1297
redirect_from:
  - /2021080/docs/password-management-overview
  - /2021080/docs/en/password-management-overview
  - /docs/password-management-overview
  - /docs/en/password-management-overview
  - /docs/scos/user/features/202200.0/customer-account-management-feature-overview/password-management-overview.html
  - /docs/scos/user/features/202311.0/customer-account-management-feature-overview/password-management-overview.html
  - /docs/scos/user/features/202204.0/customer-account-management-feature-overview/password-management-overview.html
---

*Password Management* lets Spryker admins manage customer account passwords. It also lets B2B and B2C Shoppers manage their own account passwords.

When you create a customer account in the Back Office, you do not enter the password. Instead, you can select to send a password reset email to the customer account's email address. This way, the customer knows that the account has been created, and they need to reset the password to access it. To learn how Spryker admin sends password reset emails when creating customer accounts, see [Create a customer](/docs/pbc/all/customer-relationship-management/latest/base-shop/manage-in-the-back-office/customers/create-customers.html).

You can create customer accounts by [importing](/docs/dg/dev/data-import/latest/importing-data-with-a-configuration-file.html#console-commands-to-run-import) a [`customerCSV file`](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-file-details-customer.csv.html). In this case, you can specify the passwords of the customer accounts to import, but it's not mandatory. If you do not specify the passwords, you can send password reset emails to the customers without passwords by running `console customer:password:set`. Also, you can send password reset emails to all customers by running console `customer:password:reset`. To learn how a developer can import customer data, see [Importing Data with a Configuration File](/docs/dg/dev/data-import/latest/importing-data-with-a-configuration-file.html).

With the help of [Storefront API](/docs/integrations/spryker-api/storefront-api/storefront-api.html), you can change and reset customer account passwords. This can be useful when you want to use a single authentication in all the apps connected to your shop. To learn how a developer can do it, see [Change a customer's password](/docs/pbc/all/identity-access-management/latest/manage-using-glue-api/glue-api-manage-customer-passwords.html#change-a-customers-password) and [Reset a customer's password](/docs/pbc/all/identity-access-management/latest/manage-using-glue-api/glue-api-manage-customer-passwords.html#reset-a-customers-password).

On the Storefront, it's mandatory to enter a password when creating a customer account. After the account is created, you can update the password in the customer account or request a password reset using email.

## Password reset protection

Every password reset request sends an email to the requested address. To prevent automated scripts from flooding a mailbox with reset emails, the password reset forms and APIs limit the number of requests per email address and can require a CAPTCHA.

The request limits and the CAPTCHA of the password reset forms are available since release 202612.0, with the following module versions:

<div class="width-100">

| PROTECTION | APPLICATION | MODULE VERSIONS |
| --- | --- | --- |
| Request limit | Storefront | `spryker/customer` 7.92.0 or later |
| Request limit | Storefront API and Glue REST API | `spryker/customer` 7.92.0 or later, `spryker/customers-rest-api` 1.38.0 or later |
| Request limit | Back Office | `spryker/security-gui` 2.13.0 or later |
| Request limit | Merchant Portal | `spryker/security-merchant-portal-gui` 4.10.0 or later |
| CAPTCHA | Storefront | `spryker/captcha` 1.1.0 or later, `spryker-shop/customer-page` 2.94.0 or later |
| CAPTCHA | Back Office | `spryker/captcha` 1.1.0 or later, `spryker/security-gui` 2.13.0 or later |
| CAPTCHA | Merchant Portal | `spryker/captcha` 1.1.0 or later, `spryker/security-merchant-portal-gui` 4.10.0 or later |

</div>

### Request limits

The limit counts the password reset requests for one email address from any IP address, including requests for an email address without an account. The counting window starts with the first request. After the limit is reached, no reset email is sent until the counting window ends, and the request is answered as follows:

- The Storefront, Back Office, and Merchant Portal password reset forms show the `Too many password reset requests. Please try again later.` message. On the Storefront, the message is the `customer.password.recovery.limit_reached` glossary key.
- The password reset endpoints of the Storefront API and Glue REST API respond with the `429 Too Many Requests` HTTP status and the `428` error code.

To configure the limits, in the Back Office, go to **Configuration** > **Security** > **Password Reset**. The tab has two groups of settings with the global scope:

- **Customer Accounts**: Applies to the Storefront password reset form and the password reset APIs.
- **User Accounts**: Applies to the Back Office and Merchant Portal password reset forms. Both forms reset the same user account, so they share one counter per email address.

<div class="width-100">

| SETTING | KEY | DEFAULT | DESCRIPTION |
| --- | --- | --- | --- |
| Requests per Email Address | `security:password_reset:customer:number_of_requests`, `security:password_reset:user:number_of_requests` | 3 | Defines the number of password reset requests for one email address within the counting window after which no reset email is sent. A whole number from 1 to 100. |
| Counting Window (Minutes) | `security:password_reset:customer:counting_window`, `security:password_reset:user:counting_window` | 15 | Defines the time period in minutes, starting with the first request, within which the password reset requests for one email address are counted. A whole number from 1 to 1440. |

</div>

The limit of the Back Office and Merchant Portal password reset forms applies only while the security blocker of the application is enabled: `SecurityGuiConfig::IS_BACKOFFICE_USER_SECURITY_BLOCKER_ENABLED` for the Back Office and `SecurityMerchantPortalGuiConfig::MERCHANT_PORTAL_SECURITY_BLOCKER_ENABLED` for the Merchant Portal.

### CAPTCHA

If the [CAPTCHA feature](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-the-captcha-feature.html) is installed, the password reset forms of the Storefront, Back Office, and Merchant Portal require a CAPTCHA for every request while the **Enable CAPTCHA** setting is on. To switch it on, in the Back Office, go to **Configuration** > **Security** > **CAPTCHA**. Unlike the login forms, the password reset forms ask for the CAPTCHA in both CAPTCHA modes. A request without a valid CAPTCHA solution does not send a reset email.

To install the request limits and the CAPTCHA of the password reset forms in an existing project, see [Security release notes 202612.0](/docs/about/all/releases/security-releases/security-release-notes-202612.0.html#request-limits-and-captcha-for-password-reset).

## Related Business User documents

|BACK OFFICE USER GUIDES|
|---|
| [Get a general idea of Customer Account](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-accounts-overview.html)  |
| [Get a general idea of Customer Registration](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-registration-overview.html)   |
| [Get a general idea of Customer Login](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-login-overview.html)  |
| [Get a general idea of Customer Groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html)   |
| [Get a general idea of Password Management](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/password-management-overview.html)  |
