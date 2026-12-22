---
title: Security release notes 202612.0
description: Security updates released for version 202612.0
last_updated: Dec 21, 2026
template: concept-topic-template
publish_date: "2026-10-13"
redirect_from:
- /docs/about/all/releases/security-releases/security-release-notes-202610.0.html
- /docs/about/all/releases/security-releases/security-release-notes-202611.0.html
---

This document describes the security-related issues that have been recently resolved.

For additional support with this content, [contact our support](https://support.spryker.com/). If you found a new security vulnerability, contact us at [security@spryker.com](mailto:security@spryker.com).

## Brute-force protection and CAPTCHA for login

{% info_block infoBox "Security improvement" %}

This is a security improvement, not a fix of a vulnerability. We recommend that you install it to harden the logins of your shop against automated password guessing.

{% endinfo_block %}

The login protection counted failed logins per IP address. An attacker who switched IP addresses was not blocked, so they could keep guessing the password of an account. This applies to the logins of the Storefront, Back Office, Merchant Portal, Agent Assist, and the APIs.

### Install the security improvement

The login brute-force protection also counts the login attempts per account, regardless of the IP address, and blocks the account after too many attempts.

To install the login brute-force protection, follow [Install the login brute-force protection](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-the-login-brute-force-protection.html).

### Optional: Add a CAPTCHA to the login forms

The CAPTCHA feature adds a CAPTCHA to the login forms of the Storefront, Back Office, and Merchant Portal, and checks the solution before the password, which slows down automated password guessing. With the CAPTCHA feature, the login brute-force protection also requires a CAPTCHA for every login after many failed logins across all accounts. This protects against password spraying, an attack that tries one password against many accounts. As the CAPTCHA provider, you can use ALTCHA, which works without third-party services, or Google reCAPTCHA.

To add the CAPTCHA, follow these guides:

1. [Install the CAPTCHA feature](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-the-captcha-feature.html).
2. Install [ALTCHA](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-altcha.html) or [Google reCAPTCHA](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-google-recaptcha.html) as the CAPTCHA provider.

## Stripe payment page can be accessed by unauthenticated users

Due to missing access controls, the Stripe payment page could be accessed by unauthenticated users. This could lead to the exposure of sensitive information, including customers' names, phone numbers, and addresses. Also, a visitor who was not logged in could cancel any order through the payment cancel page. Exploiting either issue requires knowledge of the randomly generated order reference.

### Affected modules

- `spryker-shop/payment-page`: < 1.9.0
- `spryker-eco/stripe`: < 1.1.0

### Fix the vulnerability

After the fix, only the following visitors can open the Stripe payment page:

- A logged-in customer who owns the order.
- A guest whose current session placed the order.
- A visitor who returns from Stripe with the `payment_intent_client_secret` query parameter of the order's PaymentIntent.

A visitor who is not logged in and does not meet these conditions is redirected to the login page. A logged-in customer who does not own the order is redirected to the home page. Also, a visitor who is not logged in can cancel an order on the payment cancel page only when the current session placed the order.

1. Update the affected packages:

```bash
composer update spryker-eco/stripe:"^1.1.0" spryker-shop/payment-page:"^1.9.0"
composer show spryker-eco/stripe spryker-shop/payment-page # Verify the versions
```

2. The update adds the `StripePaymentDetailsRequest` transfer and the `/stripe/gateway/get-payment-details-by-request` backend gateway route. Generate the transfers and rebuild the backend gateway route cache. Without the rebuilt route cache, the payment page fails with a 404 error from the backend gateway.

```bash
console transfer:generate
console router:cache:warm-up:backend-gateway
```

3. To return customers to the payment page after they log in, make sure `RedirectUriCustomerRedirectStrategyPlugin` is registered. If your project uses `LastVisitedPageCustomerRedirectStrategyPlugin`, register `RedirectUriCustomerRedirectStrategyPlugin` before it.

**src/Pyz/Yves/CustomerPage/CustomerPageDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\CustomerPage;

use SprykerShop\Yves\CustomerPage\CustomerPageDependencyProvider as SprykerShopCustomerPageDependencyProvider;
use SprykerShop\Yves\CustomerPage\Plugin\CustomerPage\RedirectUriCustomerRedirectStrategyPlugin;

class CustomerPageDependencyProvider extends SprykerShopCustomerPageDependencyProvider
{
    /**
     * @return array<\SprykerShop\Yves\CustomerPageExtension\Dependency\Plugin\CustomerRedirectStrategyPluginInterface>
     */
    protected function getAfterLoginCustomerRedirectPlugins(): array
    {
        return [
            new RedirectUriCustomerRedirectStrategyPlugin(),
        ];
    }
}
```

4. If your project overrides `SprykerEco\Yves\Stripe\Controller\PaymentController` or `SprykerShop\Yves\PaymentPage\Controller\PaymentCancelController`, apply the same access checks to your overrides.

5. If your project calls `StripeFacade::getPaymentDetails()` or `StripeClient::getPaymentDetails()`, replace the calls with `getPaymentDetailsByRequest()`. The old methods are deprecated and now return an unsuccessful response unless the passed customer reference belongs to the order owner.

{% info_block warningBox "Verification" %}

1. Place an order with Stripe as a logged-in customer.
2. In a private browser window, open `/stripe/payment?orderReference={order_reference}`. Make sure you are redirected to the login page and the URL contains the `redirectUri` parameter.
3. Log in as the customer who placed the order. Make sure you are redirected to the payment page.
4. Log in as a different customer and open the same URL. Make sure you are redirected to the home page.

{% endinfo_block %}

## SQL injection in the content item list of the Back Office

When you add a content item to a CMS page or block in the Back Office, the CMS editor shows a list of available content items. The endpoint that returns this list did not escape a request parameter before using it in a database query. As a result, an authenticated Back Office user could run arbitrary SQL queries against the application database.

### Affected modules

- `spryker/content-gui`: < 3.2.2

### Fix the vulnerability

Update the affected package:

```bash
composer update spryker/content-gui:"^3.2.2"
```

{% info_block warningBox "Verification" %}

1. In the Back Office, open a CMS page or block for editing.
2. In the content editor, add a content item, for example a banner. Make sure the list of content items is displayed and you can select an item.

{% endinfo_block %}

## SQL injection in the product relation rule builder of the Back Office

When you create or edit a product relation in the Back Office, you use the rule builder to define which products are related. The rule builder converts these rules into a database query. The rules were not escaped before being used in the query. As a result, an authenticated Back Office user could run arbitrary SQL queries against the application database.

### Affected modules

- `spryker/propel-query-builder`: < 0.3.7
- `spryker/product-relation-gui`: < 2.2.3

### Fix the vulnerability

Update the affected packages:

```bash
composer update spryker/propel-query-builder:"^0.3.7" spryker/product-relation-gui:"^2.2.3"
```

## Company user takeover through the Add company user form

On the Storefront, a company administrator can add users to their company on the **Add company user** page. The form submission was not validated correctly, so a company administrator could overwrite a company user that belongs to another company. As a result, the affected user was moved to the attacker's company and lost access to their own company, and data linked to that user, such as shared carts and shopping lists, became available in the attacker's company.

### Affected modules

- `spryker/company-user`: < 2.25.0
- `spryker-shop/company-page`: < 2.39.0

### Fix the vulnerability

Update the affected packages:

```bash
composer update spryker/company-user:"^2.25.0" spryker-shop/company-page:"^2.39.0"
```

## Session fixation on login

A session ID is the value stored in the session cookie that identifies a user to the application. Storefront, Back Office and Merchant Portal applications did not regenerate the session ID when a user logged in, including after completing the multi-factor authentication (MFA) step.

Because the session ID remained unchanged, the application was vulnerable to session fixation attacks. An attacker who could set a known session ID in a victim's browser before the victim logged in could gain authenticated access once the victim completed login. The attacker could then act on behalf of the victim without knowing their credentials.

### Affected modules

- `spryker/multi-factor-auth`: < 2.10.0
- `spryker/multi-factor-auth-merchant-portal`: < 2.5.0
- `spryker/security`: < 1.12.0
- `spryker-shop/session-agent-validation`: < 1.3.0

### Fix the vulnerability

After the fix, the application generates a new session ID when a user logs in, so a session ID issued before login cannot be used to access the authenticated session.

Update the affected packages:

```bash
composer update spryker/multi-factor-auth:"^2.10.0" spryker/multi-factor-auth-merchant-portal:"^2.5.0" spryker/security:"^1.12.0" spryker-shop/session-agent-validation:"^1.3.0"
```

{% info_block warningBox "Verification" %}

1. On the Storefront, open the login page and, in your browser's developer tools, note the value of the session cookie.
2. Log in. If MFA is enabled, complete the MFA step.
3. Make sure the value of the session cookie differs from the value you noted before login.
4. Repeat the steps in the Back Office and Merchant Portal.

{% endinfo_block %}

## Server-side template injection in CMS content

The content of CMS pages and CMS blocks can contain Twig code. The Storefront renders this code when it displays a CMS page or block, and an e-mail renders it when it embeds a CMS block with the `renderCmsBlockAsTwig` Twig function. This content is written in the Back Office, but it was rendered with the same Twig environment as the application templates. As a result, a Back Office user who could edit CMS content could call every Twig function and filter of the application, which holds the application service container. This could potentially expose application configuration and secrets and lead to code execution on the server.

### Affected modules

- `spryker/cms-block`: < 3.12.0
- `spryker/cms-content-widget`: < 1.15.0
- `spryker/twig`: < 3.36.0

### Fix the vulnerability

The fix adds a Twig sandbox for CMS content. A Twig sandbox is a separate Twig environment that rejects every tag, filter, function, and method call that its security policy does not allow. The sandbox is disabled by default, so CMS content is rendered as before until you enable it.

When the sandbox is enabled, CMS content has the following restrictions:

- The tags, filters, functions, and tests that render a template from a string, read environment variables, constants, or enums, or dump variables are not available, for example the `include` and `extends` tags and the `template_from_string`, `constant`, `getenv`, and `dump` functions. The `getTwigSandboxRestrictedTags()`, `getTwigSandboxRestrictedFilters()`, `getTwigSandboxRestrictedFunctions()`, and `getTwigSandboxRestrictedTests()` methods of `CmsContentWidgetConfig` and `CmsBlockConfig` return the full lists.
- The `include()` and `source()` functions load only `.twig` and `.html` templates whose names don't start with `/` or contain `..`, for example `{% raw %}{{ include('@MyModule/cms/snippet.twig') }}{% endraw %}`. An included template is rendered in the sandbox as well. The `getTwigSandboxAllowedTemplateExtensions()` method of `CmsContentWidgetConfig` and `CmsBlockConfig` returns the allowed extensions.
- The `configurationValue()` and `configurationValues()` functions don't return the settings that the configuration schema marks as `secret`.
- Only the methods of transfer objects can be called, except the methods that change data, such as `setName()` and `fromArray()`.
- The `app` global variable is not available.
- The `map`, `filter`, `reduce`, and `sort` filters accept only arrow functions, not PHP function names.
- On the Storefront, `render()` and `controller()` render only application paths and controller actions, for example `{% raw %}{{ render('/en/cart') }}{% endraw %}`. In e-mails, `render()` and `controller()` are not available by default. If you remove them from `CmsBlockConfig::getTwigSandboxRestrictedFunctions()`, they have the same limits as on the Storefront.

Content widgets, such as `product`, `cms_block`, and `content_banner`, work as before. If an output expression uses a restricted filter, function, test, or method, for example `{% raw %}{{ constant('PHP_VERSION') }}{% endraw %}`, it renders `ACCESS RESTRICTED` instead, and the restriction is logged as a warning. If content uses a restricted tag, or a restricted call outside an output expression, the whole content renders `ACCESS RESTRICTED`. This applies to both the Storefront and e-mails. With debug mode enabled, a restriction throws `Twig\Sandbox\SecurityError` instead.

1. Update the affected packages and their dependencies:

```bash
composer update spryker/twig spryker/cms-block spryker/cms-content-widget twig/twig --with-dependencies
composer show spryker/twig spryker/cms-block spryker/cms-content-widget twig/twig # Verify the versions
```

Make sure the installed Spryker packages have at least the fixed versions listed in the previous section and that `twig/twig` is 3.29.0 or later. The sandbox requires `twig/twig` 3.29.0 or later. With an earlier version, rendering CMS content in the sandbox throws `TwigSandboxNotSupportedException`.

2. Before you enable the sandbox, check the Twig code of your CMS pages and CMS blocks, including the CMS blocks embedded in e-mails. Replace the code that uses a restricted feature.

3. To render the content of CMS pages and CMS blocks on the Storefront in the sandbox, enable it:

**src/Pyz/Yves/CmsContentWidget/CmsContentWidgetConfig.php**

```php
<?php

namespace Pyz\Yves\CmsContentWidget;

use Spryker\Yves\CmsContentWidget\CmsContentWidgetConfig as SprykerCmsContentWidgetConfig;

class CmsContentWidgetConfig extends SprykerCmsContentWidgetConfig
{
    public function isTwigContentSandboxEnabled(): bool
    {
        return true;
    }
}
```

4. To render the CMS blocks embedded in e-mails in the sandbox, enable it:

**src/Pyz/Zed/CmsBlock/CmsBlockConfig.php**

```php
<?php

namespace Pyz\Zed\CmsBlock;

use Spryker\Zed\CmsBlock\CmsBlockConfig as SprykerCmsBlockConfig;

class CmsBlockConfig extends SprykerCmsBlockConfig
{
    public function isPlaceholderTwigSandboxEnabled(): bool
    {
        return true;
    }
}
```

5. The sandbox allows every Twig function and filter that is not restricted, including the ones your project adds. If your project adds a Twig function or filter that reads configuration, secrets, or files, or that renders other templates, add it to the restricted list in the same config class. Keep the default restricted names, for example:

```php
public function getTwigSandboxRestrictedFunctions(): array
{
    return array_merge(parent::getTwigSandboxRestrictedFunctions(), ['yourProjectFunction']);
}
```

{% info_block warningBox "Verification" %}

1. In the Back Office, go to **Content** > **Pages** and edit a CMS page. Add `{% raw %}{{ constant('PHP_VERSION') }}{% endraw %}` to its content and publish the page.
2. With debug mode disabled, open the page on the Storefront. Make sure the page shows `ACCESS RESTRICTED` instead of the PHP version.
3. Make sure your CMS pages and CMS blocks that use content widgets are displayed as before.

{% endinfo_block %}

## Rate limiting protection for email change on the StoreFront

The StoreFront email-change function had no rate limit, which allowed an authenticated user to send unlimited confirmation emails to any address. Confirmation emails are now rate-limited per customer and per recipient address.

### Affected modules

- `spryker/customer`: < 7.88.0
- `spryker/customer-data-change-request`: < 1.4.0
- `spryker/redis`: < 2.15.0
- `spryker/security-blocker`: < 1.4.0
- `spryker-shop/customer-page`: < 2.88.1
- `spryker/storage-redis`: < 1.10.1

### Fix the vulnerability

When a customer changes their email address on the Storefront profile page, the application sends a verification email to the new address. After the update, the application limits email change requests per customer and per target email address. By default, a customer can request an email change up to 3 times within 15 minutes, and a target email address can receive up to 3 verification emails within 15 minutes, regardless of which customer requests them. When the limit is reached, the email address is not changed, no verification email is sent, and the customer sees an error message on the profile page.

1. Update the affected packages:

```bash
composer update spryker/customer:"^7.88.0" spryker/customer-data-change-request:"^1.4.0" spryker/redis:"^2.15.0" spryker/security-blocker:"^1.4.0" spryker-shop/customer-page:"^2.88.1" spryker/storage-redis:"^1.10.1"
```

2. Generate the transfers:

```bash
console transfer:generate
```

3. To show the error message when the limit is reached, add the following translations to `data/import/common/common/glossary.csv`:

```csv
customer.change_customer_email_limit_exceeded,"You reached the limit of email change requests. Please try again later.",en_US
customer.change_customer_email_limit_exceeded,"Sie haben das Limit für Anfragen zur Änderung der E-Mail-Adresse erreicht. Bitte versuchen Sie es später erneut.",de_DE
```

4. Import the glossary:

```bash
console data:import:glossary
```

5. Optional: To change the default limit, override the `EMAIL_CHANGE_REQUEST_LIMIT` and `EMAIL_CHANGE_REQUEST_LIMIT_TTL_SECONDS` constants on the project level. To disable the limit, set `EMAIL_CHANGE_REQUEST_LIMIT` to `0`.

**src/Pyz/Zed/CustomerDataChangeRequest/CustomerDataChangeRequestConfig.php**

```php
<?php

namespace Pyz\Zed\CustomerDataChangeRequest;

use Spryker\Zed\CustomerDataChangeRequest\CustomerDataChangeRequestConfig as SprykerCustomerDataChangeRequestConfig;

class CustomerDataChangeRequestConfig extends SprykerCustomerDataChangeRequestConfig
{
    protected const int EMAIL_CHANGE_REQUEST_LIMIT = 3;

    protected const int EMAIL_CHANGE_REQUEST_LIMIT_TTL_SECONDS = 900;
}
```

{% info_block warningBox "Verification" %}

1. On the Storefront, log in as a customer and go to the profile page.
2. Change the email address and save the form. Repeat 3 times. Make sure each submission sends a verification email to the new address.
3. Submit the form with a new email address for the 4th time within 15 minutes. Make sure an error message about the reached limit is displayed and no verification email is sent.

{% endinfo_block %}

## Rate limiting protection for password change

On the Storefront, Back Office, and Merchant Portal, a logged-in user can change their password by entering their current password, a new password, and a confirmation of the new password. The password change forms did not limit the number of attempts. The number of password change attempts is now limited per user.

### Affected modules

- `spryker/customer`: < 7.89.0
- `spryker/customers-rest-api`: < 1.36.0
- `spryker/user`: < 3.36.0
- `spryker/user-merchant-portal-gui`: < 4.5.0

### Fix the vulnerability

After the update, when a user reaches the limit of password change attempts, the password is not changed and the user sees an error message.

1. Update the affected packages:

```bash
composer update spryker/customer:"^7.89.0" spryker/customers-rest-api:"^1.36.0" spryker/user:"^3.36.0" spryker/user-merchant-portal-gui:"^4.5.0"
```

2. To show the error message on the Storefront when the limit is reached, add the following translations to `data/import/common/common/glossary.csv`:

```csv
customer.password.change_limit_exceeded,"You reached the limit of password change attempts. Please try again later.",en_US
customer.password.change_limit_exceeded,"Sie haben das Limit für Versuche zur Änderung des Passworts erreicht. Bitte versuchen Sie es später erneut.",de_DE
```

3. Import the glossary:

```bash
console data:import:glossary
```

## Rate limiting protection for MFA code requests

{% info_block infoBox "Security improvement" %}

This is a security improvement, not a fix of a vulnerability. We recommend that you install it to harden the [multi-factor authentication (MFA)](/docs/pbc/all/multi-factor-authentication/latest/multi-factor-authentication.html) flow.

{% endinfo_block %}

When an account has MFA enabled, the application sends a one-time verification code to the account owner, for example, by email, after the user submits a valid email and password on the login form. The same request sends the first code when a user activates MFA for their account. This applies to the Storefront, Back Office, and Merchant Portal, and to the Glue APIs.

The number of code requests was not limited. A person who knew the password of an account, or who had an authenticated session for MFA activation, could request codes repeatedly, and each request sent a new email to the account owner. To prevent flooding the inbox of the account owner, the number of code requests is now limited. By default, an account can request up to 3 MFA codes within 15 minutes. The limit counts the code requests for login and for MFA activation together. When the limit is reached, no code is sent, and the user sees an error message. The Glue APIs respond with the `429` HTTP status and the `5911` error code.

### Affected modules

- `spryker/multi-factor-auth`: < 2.13.0
- `spryker/multi-factor-auth-merchant-portal`: < 2.8.0

### Install the security improvement

1. Update the affected packages:

```bash
composer update spryker/multi-factor-auth:"^2.13.0" spryker/multi-factor-auth-merchant-portal:"^2.8.0"
```

2. Generate the transfers:

```bash
console transfer:generate
```

3. To show the error message on the Storefront when the limit is reached, add the following translations to `data/import/common/common/glossary.csv`:

```csv
multi_factor_auth.send_code.error.limit_reached,"Too many verification codes were requested. Please try again later.",en_US
multi_factor_auth.send_code.error.limit_reached,"Es wurden zu viele Bestätigungscodes angefordert. Bitte versuchen Sie es später erneut.",de_DE
```

4. Import the glossary:

```bash
console data:import:glossary
```

5. Optional: To change the default limit, see [Install the Multi-Factor Authentication feature](/docs/pbc/all/multi-factor-authentication/latest/install-multi-factor-authentication-feature.html#configure-the-mfa-code-request-limit).

## Vulnerability in the @angular/router package of the Merchant Portal

The Merchant Portal frontend is built with Angular. The `@angular/router` package, which handles navigation between Merchant Portal pages, has a known security vulnerability in versions 22.0.0 to 22.1.x. This issue affects only projects that use the Merchant Portal.

### Affected packages

- `@angular/router`: >= 22.0.0 < 22.2.0

### Check if your project is affected

To check if your project uses a vulnerable version of `@angular/router`, run an npm audit:

```bash
docker/sdk cli "npm audit"
```

If the output reports `@angular/router`, apply the fix.

### Fix the vulnerability

To fix the vulnerability, update the Spryker packages that define the Angular dependencies of the Merchant Portal, and then update all `@angular/*` packages to 22.2.3. All `@angular/*` packages must have the same version to work together.

1. Update the Spryker packages:

```bash
composer update spryker/falcon-ui:"^0.1.5" spryker-shop/date-time-configurator-page-example:"^0.7.5" spryker/zed-ui:"^4.5.1"
```

2. Update the npm packages:

```bash
docker/sdk cli "npm update --workspaces"
```

{% info_block warningBox "Verification" %}

1. Make sure that all `@angular/*` packages are on version 22.2.3 and that each package is installed only once:

```bash
npm ls | grep -E '@angular/[a-z-]+@'
```

2. Make sure that the packages are hosted to the project root: the `node_modules/@angular/core` directory exists, and the following command returns `0`:

```bash
grep -c 'zed-ui/node_modules/@angular/' package-lock.json
```

3. Make sure that the audit no longer reports `@angular/router`:

```bash
docker/sdk cli "npm audit | grep -A3 '@angular/router'"
```

4. Build the Merchant Portal and make sure the build succeeds:

```bash
docker/sdk cli "npm run mp:build"
```

{% endinfo_block %}

## Cross-merchant price disclosure in the Merchant Portal

In the Merchant Portal, the price tables on the abstract and concrete product edit pages load their data from separate endpoints. These endpoints did not check whether the requested product belongs to the merchant of the current user. As a result, an authenticated merchant user could read the prices of another merchant's products, including prices negotiated with specific business customers through merchant relations.

### Affected modules

- `spryker/product-merchant-portal-gui`: < 5.6.0

### Fix the vulnerability

Update the affected package:

```bash
composer update spryker/product-merchant-portal-gui:"^5.6.0"
```

## Missing CSRF token validation on login

A cross-site request forgery (CSRF) token is a random value that a form submits to prove that the request comes from the application's own page. The login forms of the Storefront, Back Office, Merchant Portal, and Agent Assist rendered a CSRF token but did not validate it. As a result, a malicious website could silently log a victim in to an account controlled by the attacker. The attacker could then see the actions that the victim performed in that account, for example, the addresses or payment details they entered.

### Affected modules

- `spryker/agent-security-merchant-portal-gui`: < 2.5.0
- `spryker/security`: < 1.13.0
- `spryker/security-gui`: < 2.11.0
- `spryker/security-merchant-portal-gui`: < 4.8.0
- `spryker-shop/agent-page`: < 1.28.0
- `spryker-shop/customer-page`: < 2.89.0

### Fix the vulnerability

Update the affected packages:

```bash
composer update spryker/agent-security-merchant-portal-gui:"^2.5.0" spryker/security:"^1.13.0" spryker/security-gui:"^2.11.0" spryker/security-merchant-portal-gui:"^4.8.0" spryker-shop/agent-page:"^1.28.0" spryker-shop/customer-page:"^2.89.0"
```

{% info_block warningBox "Login templates overridden on the project level" %}

After the update, the application rejects every login request without a valid CSRF token. If your project overrides a login form template, make sure the template renders the `_token` field of the form. Otherwise, no user can log in.

{% endinfo_block %}

## Unencrypted storage of secret configuration settings

A configuration setting with the `secret: true` flag in its YAML schema stores its value encrypted in the database. The application encrypted a value only when it was saved. When a release or a project schema override changed the flag of a setting from `secret: false` to `secret: true`, the values that were already stored stayed in plain text. As a result, a credential could remain unencrypted in the database and in database dumps, and Zed read it as an empty value. Also, the Back Office showed the stored value of a secret setting of the `text` or `json` type.

### Affected modules

- `spryker/configuration`: < 1.10.0

### Fix the vulnerability

After the fix, `configuration:sync` checks every stored value against the `secret` flag of its setting, in all scopes. The command encrypts a plain-text value of a secret setting and decrypts an encrypted value of a non-secret setting. The Back Office no longer shows the stored value of a secret setting of the `text` or `json` type.

1. Update the affected package:

```bash
composer update spryker/configuration:"^1.10.0"
```

2. Make sure that your deploy runs `configuration:sync` with access to the database, for example, in `config/install/production.yml`. Without a database, for example, in the image build, the command skips the check of the stored values and prints a warning.

3. Run the command:

```bash
console configuration:sync
```

4. Rotate every credential that the command reports with the `Rotate this credential` message. The credential was stored unencrypted, so it can be in database dumps or backups.

{% info_block warningBox "Verification" %}

1. In the Back Office, go to **Configuration** and open a setting that has the `secret: true` flag and the `text` or `json` type. Make sure the field does not show the stored value.
2. Run `console configuration:sync` again. Make sure the command does not report the `Rotate this credential` message.

{% endinfo_block %}

## Vulnerabilities in third-party dependencies

Several third-party dependencies were updated to address publicly known vulnerabilities present in earlier versions. The updated dependencies are listed below.

### Affected packages

- `grpc/grpc`: < 1.84.1
- `guzzlehttp/guzzle`: >= 7.0.0 < 7.19.1, >= 8.0.0 < 8.8.1
- `nette/php-generator`: < 4.2.5
- `phpseclib/phpseclib`: < 1.0.31, >= 2.0.0 < 2.0.56, >= 3.0.0 < 3.0.58, >= 4.0.0 < 4.0.3
- `symfony/browser-kit`: < 7.4.27
- `symfony/cache`: < 7.4.27
- `symfony/config`: < 7.4.23
- `symfony/dom-crawler`: < 7.4.27
- `symfony/error-handler`: < 7.4.27
- `symfony/expression-language`: < 7.4.27
- `symfony/filesystem`: < 7.4.23
- `symfony/form`: < 7.4.27
- `symfony/framework-bundle`: < 7.4.27
- `symfony/html-sanitizer`: < 7.4.27
- `symfony/http-client`: < 7.4.27
- `symfony/http-foundation`: < 7.4.27
- `symfony/http-kernel`: < 6.4.53
- `symfony/mailer`: < 7.4.27
- `symfony/mime`: < 7.4.27
- `symfony/monolog-bridge`: < 7.4.27
- `symfony/psr-http-message-bridge`: < 7.4.27
- `symfony/routing`: < 7.4.27
- `symfony/security-bundle`: < 7.4.27
- `symfony/security-core`: < 7.4.27
- `symfony/security-http`: < 7.4.27
- `symfony/serializer`: < 7.4.27
- `symfony/validator`: < 7.4.23
- `symfony/yaml`: < 7.4.23

### Fix the vulnerability

```bash
composer update grpc/grpc guzzlehttp/guzzle nette/php-generator phpseclib/phpseclib symfony/browser-kit symfony/cache symfony/config symfony/dom-crawler symfony/error-handler symfony/expression-language symfony/filesystem symfony/form symfony/framework-bundle symfony/html-sanitizer symfony/http-client symfony/http-foundation symfony/http-kernel symfony/mailer symfony/mime symfony/monolog-bridge symfony/psr-http-message-bridge symfony/routing symfony/security-bundle symfony/security-core symfony/security-http symfony/serializer symfony/validator symfony/yaml
```

## Vulnerability in the egulias/email-validator package

Spryker uses the `egulias/email-validator` package to validate email addresses. In versions earlier than 4.0.5, the RFC validation of this package stops reading an address at the `]` character that closes a domain literal, such as `[127.0.0.1]`, and ignores the rest of the input. As a result, an address like `user@[127.0.0.1]>` followed by a line break and arbitrary text is reported as valid. If such an address is used in an email header, the extra text can inject additional headers into the email.

### Affected packages

- `egulias/email-validator`: < 4.0.5

### Affected modules

- `spryker/egulias`: < 1.2.0

### Fix the vulnerability

The fixed version of `egulias/email-validator` is a new major version. The `spryker/egulias` module supports this version starting from 1.2.0, so you need to update both packages:

```bash
composer update spryker/egulias:"^1.2.0" egulias/email-validator:"^4.0.5"
```

## Vulnerability in the lcobucci/jwt package

Spryker uses the `lcobucci/jwt` package to create and validate JSON Web Tokens (JWTs) for OAuth authentication. Versions of `lcobucci/jwt` earlier than 5.6.2 have a publicly known security vulnerability.

### Affected packages

- `lcobucci/jwt`: < 5.6.2

### Affected modules

- `spryker/oauth`: < 2.20.0
- `spryker/oauth-dummy`: < 1.2.0
- `spryker-feature/agentic-commerce`: < 0.12.1

### Fix the vulnerability

The fixed version of `lcobucci/jwt` is a new major version. The Spryker modules support this version starting from the versions in the following command, so you need to update them together with `lcobucci/jwt`. If your project does not use `spryker/oauth-dummy` or `spryker-feature/agentic-commerce`, remove them from the command.

```bash
composer update spryker/oauth:"^2.20.0" spryker/oauth-dummy:"^1.2.0" spryker-feature/agentic-commerce:"^0.12.1" webmozart/assert:"^2.6.0" lcobucci/jwt:"^5.6.2"
```

## Vulnerabilities in the predis/predis package

Spryker uses the `predis/predis` package to connect to Redis, which stores sessions, cache, and key-value storage data. Versions of `predis/predis` earlier than 3.7.1 have three publicly known security vulnerabilities: one critical and two low. The critical vulnerability, [CVE-2026-84372](https://github.com/advisories/GHSA-w6f5-v2h6-g786), lets an attacker inject Redis commands or cause a denial of service through line breaks in pipelined commands on aggregate connections, such as clusters and replication setups.

### Affected packages

- `predis/predis`: < 3.7.1

### Affected modules

- `spryker/redis`: < 2.17.0

### Fix the vulnerability

The `spryker/redis` module supports the fixed versions of `predis/predis` starting from 2.17.0, so you need to update both packages:

```bash
composer update spryker/redis:"^2.17.0" predis/predis:"^3.8.0"
```

## Vulnerabilities in third-party npm dependencies

Several third-party npm dependencies were updated to address publicly known vulnerabilities present in earlier versions. The updated dependencies are listed below.

### Affected packages

- `vite`: >= 4.0.0 < 6.4.6, >= 7.0.0 < 7.3.8, >= 8.0.0 < 8.1.7, >= 8.2.0 < 8.2.6, >= 8.3.0 < 8.3.7. For details, see [GHSA-p4f5-76q4-ffq7](https://github.com/vitejs/vite/security/advisories/GHSA-p4f5-76q4-ffq7).

### Affected modules

- `spryker/zed-ui`: < 4.8.1

### Fix the vulnerability

1. Update the affected Spryker modules that define the npm dependencies:

```bash
composer update spryker/zed-ui:"^4.8.1"
```

2. Update the npm packages:

```bash
docker/sdk cli "npm update --workspaces"
```

{% info_block warningBox "Verification" %}

Make sure that the audit no longer reports the affected packages:

```bash
docker/sdk cli "npm audit"
```

Build the frontend of each application your project uses, for example, the Storefront, Back Office, and Merchant Portal, and make sure the builds succeed:

```bash
docker/sdk cli "npm run yves"
docker/sdk cli "npm run zed"
docker/sdk cli "npm run mp:build"
```

{% endinfo_block %}

## Request limits and CAPTCHA for password reset

This is a security improvement, not a fix for a vulnerability.

The password reset forms of the Storefront, Back Office, and Merchant Portal, and the password reset endpoints of the Storefront API and Glue REST API, sent a password reset email for every request. An automated script could send any number of requests for one email address, for example, to flood the mailbox of the account owner with reset emails. The password reset forms also had no CAPTCHA to slow down automated requests.

The improvement adds the same kind of protection to password reset that the [brute-force protection of the login](#brute-force-protection-and-captcha-for-login) adds to the login forms:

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
