---
title: Install the Agentic Commerce feature
description: Learn how to install the Agentic Commerce feature, so that an AI assistant can act for a buyer in your Spryker shop with the buyer's consent.
last_updated: Dec 8, 2026
template: feature-installation-guide-template
label: early-access
keywords: ai, agentic commerce, mcp, model context protocol, oauth, delegated access, consent, cart hand-off, agent, install
related:
  - title: Agentic Commerce
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html
  - title: Storefront MCP server
    link: docs/dg/dev/ai/ai-commerce/storefront-mcp-server/storefront-mcp-server.html
  - title: Install the Storefront MCP server
    link: docs/dg/dev/ai/ai-commerce/storefront-mcp-server/install-storefront-mcp-server.html
---

<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>

This document describes how to install the [Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html). The feature lets an AI assistant act for a buyer in your shop. The buyer gives the assistant limited access. The assistant can then read prices, read carts, and give the buyer a link that opens a cart in the shop.

{% info_block warningBox "Early access" %}

This is an early-access preview. The interface, the configuration, and the package versions can change before the general release.

{% endinfo_block %}

## Install feature core

Follow the steps in the following sections to install the Agentic Commerce feature core.

### Prerequisites

Install the required features and Glue APIs:

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| Spryker Core | {VERSION} | [Install the Spryker Core feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-spryker-core-feature.html) |
| Customer Account Management | {VERSION} | [Install the Customer Account Management feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-customer-account-management-feature.html) |
| Multi-Cart | {VERSION} | [Install the Multiple Carts feature](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/install-features/install-the-multiple-carts-feature.html) |
| Company Account | {VERSION} | [Install the Company Account feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-company-account-feature.html) |
| Storefront MCP server | not versioned | [Install the Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/install-storefront-mcp-server.html) |

In addition, check the following:

- Glue Storefront is based on API Platform, and `spryker/api-platform` is installed. Without it, Glue Storefront does not find the resources of the feature.
- Yves, Glue Storefront, and Zed use the same configuration files, so that they read the same keys.
- The shop is reachable over HTTPS. The Glue Storefront host and the Yves host must each have their own domain name. In the examples of this document, they are `glue-storefront.mysprykershop.com` and `www.mysprykershop.com`.

### 1) Install the required modules

Install the required modules using Composer:

```bash
composer require spryker-feature/agentic-commerce:"{VERSION}" --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following module has been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| AgenticCommerce | vendor/spryker-feature/agentic-commerce/src/SprykerFeature/AgenticCommerce |

{% endinfo_block %}

### 2) Set up the configuration

The feature signs the access tokens of the AI assistant with its own key pair. It encrypts the refresh tokens with its own encryption key. These keys must not be the keys of your Storefront OAuth setup. With separate keys, a Storefront token never works as a token of an AI assistant, and a token of an AI assistant never works as a Storefront token.

1. Generate a key pair and an encryption key for each environment:

```bash
openssl genrsa -out agentic_commerce_private.key 2048
openssl rsa -in agentic_commerce_private.key -pubout -out agentic_commerce_public.key
openssl rand -base64 32
```

{% info_block errorBox "Keep the keys secret" %}

Generate your own keys for each environment. Never use a key from an example, a demo shop, or another project. Never commit the keys to your repository. Pass them to the shop as environment variables or as secrets of your deployment tool.

{% endinfo_block %}

2. Add the following configuration to `config/Shared/config_default.php`. The host names are examples:

| CONFIGURATION | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| AgenticCommerceConstants::ISSUER | The base URL of Glue Storefront. The token endpoint, the revocation endpoint, and the metadata documents follow from this URL. While it is empty, the OAuth endpoints answer `404`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::MCP_RESOURCE_URI | The URL of the MCP endpoint: the Glue Storefront URL followed by `/mcp`. Do not end it with `/`. While it is empty, the MCP endpoint does not accept tokens of AI assistants. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::AUTHORIZATION_ENDPOINT | The full URL of the page on the Yves host where the buyer allows or refuses access: `/connect/authorize`. While it is empty, the OAuth endpoints answer `404`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::PRIVATE_KEY | The private key in PEM format. Zed signs the access tokens with it. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::PUBLIC_KEY | The public key in PEM format. Glue Storefront checks the access tokens with it. It must differ from the public key of the Storefront OAuth setup. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY | The base64-encoded key that encrypts the refresh tokens. It must differ from `OauthConstants::ENCRYPTION_KEY`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_ENABLED | Switches `POST /oauth/register` on, so that an AI assistant can register itself as a client. The default is `false`. You need it for the steps in [Register an OAuth client](#register-an-oauth-client). | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST | The host names that a registering client may use in its redirect addresses. A client that uses another host is refused. An empty list refuses all hosts. | SprykerFeature\Shared\AgenticCommerce |

**config/Shared/config_default.php**

```php
<?php

use Spryker\Shared\Application\ApplicationConstants;
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConstants;

$config[AgenticCommerceConstants::ISSUER] = 'https://glue-storefront.mysprykershop.com';
$config[AgenticCommerceConstants::MCP_RESOURCE_URI] = 'https://glue-storefront.mysprykershop.com/mcp';
$config[AgenticCommerceConstants::AUTHORIZATION_ENDPOINT] = $config[ApplicationConstants::BASE_URL_YVES] . '/connect/authorize';
$config[AgenticCommerceConstants::PRIVATE_KEY] = str_replace('__LINE__', PHP_EOL, (string)getenv('AGENTIC_COMMERCE_PRIVATE_KEY'));
$config[AgenticCommerceConstants::PUBLIC_KEY] = str_replace('__LINE__', PHP_EOL, (string)getenv('AGENTIC_COMMERCE_PUBLIC_KEY'));
$config[AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY] = (string)getenv('AGENTIC_COMMERCE_REFRESH_TOKEN_ENCRYPTION_KEY');
$config[AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_ENABLED] = true;
$config[AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST] = ['claude.ai', '127.0.0.1', 'localhost'];
```

In this example, the `__LINE__` text stands for a line break. It lets you pass a multi-line PEM key in one line of an environment variable.

3. The feature keeps its runtime state, such as rate limit counters and cached consent checks, in Redis. By default, it uses the Redis connection of `SecurityBlocker`. To use another connection or another database index, set the `AgenticCommerceConstants::REDIS_*` constants. The following example uses a separate database index:

```php
$config[AgenticCommerceConstants::REDIS_DATABASE] = 7;
```

{% info_block warningBox "Verification" %}

Make sure that the following is true:

- `AgenticCommerceConstants::PRIVATE_KEY` and `AgenticCommerceConstants::PUBLIC_KEY` are a matching pair, and they are not the keys of `OauthConstants`.
- Open `https://glue-storefront.mysprykershop.com/.well-known/oauth-authorization-server` in a browser, or call it with `curl`. The response is a JSON document that has the `issuer`, `token_endpoint`, and `authorization_endpoint` fields. A `404` response means that the issuer, the authorization endpoint, or the public key is missing, or that the bundle in the next step is not registered yet.

{% endinfo_block %}

4. Optional: decide which scopes a self-registered client can get. Without this step, a client that registers itself gets no scopes, because the default scope list of self-registered clients is empty. Extend the Zed configuration class of the feature in your project:

**src/Pyz/Zed/AgenticCommerce/AgenticCommerceConfig.php**

```php
<?php

namespace Pyz\Zed\AgenticCommerce;

use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConfig as SharedAgenticCommerceConfig;
use SprykerFeature\Zed\AgenticCommerce\AgenticCommerceConfig as SprykerAgenticCommerceConfig;

class AgenticCommerceConfig extends SprykerAgenticCommerceConfig
{
    /**
     * @return list<string>
     */
    public function getDynamicClientRegistrationDefaultScopeCeiling(): array
    {
        return [
            SharedAgenticCommerceConfig::SCOPE_CATALOG_READ,
            SharedAgenticCommerceConfig::SCOPE_COMPANY_READ,
            SharedAgenticCommerceConfig::SCOPE_CART_READ,
            SharedAgenticCommerceConfig::SCOPE_CART_WRITE,
            SharedAgenticCommerceConfig::SCOPE_ORDER_READ,
        ];
    }
}
```

The buyer can only allow scopes that are in this list. The buyer can allow fewer scopes, but never more.

{% info_block warningBox "Verification" %}

The check for this step is part of [Register an OAuth client](#register-an-oauth-client).

{% endinfo_block %}

### 3) Set up database schema and transfer objects

Apply the database changes and generate the entity and transfer changes:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied by checking your database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_agentic_commerce_client | table | created |
| spy_agentic_commerce_client_redirect_host | table | created |
| spy_agentic_commerce_consent | table | created |
| spy_agentic_commerce_consent_lock | table | created |
| spy_agentic_commerce_consent_event | table | created |
| spy_agentic_commerce_consent_constraint | table | created |
| spy_agentic_commerce_cart_handoff | table | created |
| spy_agentic_commerce_sales_order | table | created |

Make sure the following transfer objects have been generated:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| AgenticCommerceClient | class | created | src/Generated/Shared/Transfer/AgenticCommerceClientTransfer |
| AgenticCommerceConsent | class | created | src/Generated/Shared/Transfer/AgenticCommerceConsentTransfer |
| AgenticCommerceScope | class | created | src/Generated/Shared/Transfer/AgenticCommerceScopeTransfer |
| AgenticCommerceCartHandoffRedeemRequest | class | created | src/Generated/Shared/Transfer/AgenticCommerceCartHandoffRedeemRequestTransfer |

{% endinfo_block %}

### 4) Add translations

The consent page and the pages for connected apps use glossary keys. The glossary keys of the scopes are the text that the buyer reads next to each permission.

1. Append the glossary keys to `data/import/common/common/glossary.csv`:

<details>
  <summary>data/import/common/common/glossary.csv</summary>

```csv
key,translation,locale
agentic_commerce.consent.page_title,Connect an app to your account,en_US
agentic_commerce.consent.page_title,App mit Ihrem Konto verbinden,de_DE
agentic_commerce.consent.heading,%app% wants to use your %shop% account,en_US
agentic_commerce.consent.heading,%app% möchte Ihr %shop%-Konto verwenden,de_DE
agentic_commerce.consent.return,"When you're done, you'll return to %redirect_host%.",en_US
agentic_commerce.consent.return,Danach werden Sie zu %redirect_host% zurückgeleitet.,de_DE
agentic_commerce.consent.client_uri,Website: %client_host%,en_US
agentic_commerce.consent.client_uri,Website: %client_host%,de_DE
agentic_commerce.consent.badge.verified,Verified by %shop%,en_US
agentic_commerce.consent.badge.verified,Von %shop% geprüft,de_DE
agentic_commerce.consent.badge.verified.help,%shop% has checked this app.,en_US
agentic_commerce.consent.badge.verified.help,%shop% hat diese App geprüft.,de_DE
agentic_commerce.consent.badge.unverified,Not verified,en_US
agentic_commerce.consent.badge.unverified,Nicht geprüft,de_DE
agentic_commerce.consent.badge.unverified.help,%shop% hasn't checked this app. Only continue if you know it and started this yourself.,en_US
agentic_commerce.consent.badge.unverified.help,"%shop% hat diese App nicht geprüft. Fahren Sie nur fort, wenn Sie die App kennen und diesen Vorgang selbst gestartet haben.",de_DE
agentic_commerce.consent.store.label,Store,en_US
agentic_commerce.consent.store.label,Shop,de_DE
agentic_commerce.consent.store.help,"Prices, currency and products come from this store.",en_US
agentic_commerce.consent.store.help,"Preise, Währung und Produkte stammen aus diesem Shop.",de_DE
agentic_commerce.consent.scopes.heading,What %app% can do,en_US
agentic_commerce.consent.scopes.heading,Was %app% tun darf,de_DE
agentic_commerce.consent.scopes.help,Untick anything you don't want to allow.,en_US
agentic_commerce.consent.scopes.help,"Entfernen Sie das Häkchen bei allem, was Sie nicht erlauben möchten.",de_DE
agentic_commerce.consent.no_orders,It can't place orders. You always review and order yourself.,en_US
agentic_commerce.consent.no_orders,Die App kann keine Bestellungen aufgeben. Sie prüfen und bestellen immer selbst.,de_DE
agentic_commerce.consent.duration.label,Allow for,en_US
agentic_commerce.consent.duration.label,Erlauben für,de_DE
agentic_commerce.consent.duration.days,%days% days,en_US
agentic_commerce.consent.duration.days,%days% Tage,de_DE
agentic_commerce.consent.duration.one_day,1 day,en_US
agentic_commerce.consent.duration.one_day,1 Tag,de_DE
agentic_commerce.consent.period.placeholder,Choose a period,en_US
agentic_commerce.consent.period.placeholder,Zeitraum wählen,de_DE
agentic_commerce.consent.allow,Allow access,en_US
agentic_commerce.consent.allow,Zugriff erlauben,de_DE
agentic_commerce.consent.deny,Don't allow,en_US
agentic_commerce.consent.deny,Nicht erlauben,de_DE
agentic_commerce.consent.footer,You can disconnect it at any time in Connected apps.,en_US
agentic_commerce.consent.footer,Sie können die Verbindung jederzeit unter „Verbundene Apps“ trennen.,de_DE
agentic_commerce.relogin.first,"For your security, log in again before you connect an app.",en_US
agentic_commerce.relogin.first,"Melden Sie sich zu Ihrer Sicherheit erneut an, bevor Sie eine App verbinden.",de_DE
agentic_commerce.error.invalid_link.heading,This app can't connect,en_US
agentic_commerce.error.invalid_link.heading,Diese App kann sich nicht verbinden,de_DE
agentic_commerce.error.invalid_link.body,"The link that brought you here isn't valid. Go back to the app and try again. If it keeps happening, contact the app's provider.",en_US
agentic_commerce.error.invalid_link.body,"Der Link, über den Sie hierhergekommen sind, ist ungültig. Gehen Sie zurück zur App und versuchen Sie es erneut. Wenn das weiterhin passiert, wenden Sie sich an den Anbieter der App.",de_DE
agentic_commerce.error.not_allowed.heading,%shop% doesn't allow this app yet,en_US
agentic_commerce.error.not_allowed.heading,%shop% lässt diese App noch nicht zu,de_DE
agentic_commerce.error.not_allowed.body,Only apps approved by %shop% can connect. Contact %shop% if you need this one.,en_US
agentic_commerce.error.not_allowed.body,"Nur von %shop% freigegebene Apps können sich verbinden. Wenden Sie sich an %shop%, wenn Sie diese App benötigen.",de_DE
agentic_commerce.error.no_permission.heading,Your company hasn't allowed you to connect apps,en_US
agentic_commerce.error.no_permission.heading,Ihr Unternehmen hat Ihnen das Verbinden von Apps nicht erlaubt,de_DE
agentic_commerce.error.no_permission.body,Ask your company administrator to give your role this permission.,en_US
agentic_commerce.error.no_permission.body,"Bitten Sie die Administration Ihres Unternehmens, Ihrer Rolle diese Berechtigung zu geben.",de_DE
agentic_commerce.error.expired.heading,This request has expired,en_US
agentic_commerce.error.expired.heading,Diese Anfrage ist abgelaufen,de_DE
agentic_commerce.error.expired.body,Go back to the app and start again.,en_US
agentic_commerce.error.expired.body,Gehen Sie zurück zur App und starten Sie erneut.,de_DE
agentic_commerce.error.back,Back to the shop,en_US
agentic_commerce.error.back,Zurück zum Shop,de_DE
agentic_commerce.cart_handoff.invalid.title,This cart can't be opened,en_US
agentic_commerce.cart_handoff.invalid.text,"The link to this cart is no longer valid. Go back to the app and ask for a new one.",en_US
agentic_commerce.cart_handoff.invalid.title,Dieser Warenkorb kann nicht geöffnet werden,de_DE
agentic_commerce.cart_handoff.invalid.text,"Der Link zu diesem Warenkorb ist nicht mehr gültig. Gehen Sie zurück zur App und fordern Sie einen neuen an.",de_DE
agentic_commerce.cart_handoff.validation.consent_not_active,The connection to this app is no longer active.,en_US
agentic_commerce.cart_handoff.validation.consent_not_active,Die Verbindung zu dieser App ist nicht mehr aktiv.,de_DE
agentic_commerce.cart_handoff.validation.cart_not_found,This cart could not be found.,en_US
agentic_commerce.cart_handoff.validation.cart_not_found,Dieser Warenkorb wurde nicht gefunden.,de_DE
agentic_commerce.authorize.rate_limited,Too many attempts. Please try again in a few minutes.,en_US
agentic_commerce.authorize.rate_limited,Zu viele Versuche. Bitte versuchen Sie es in einigen Minuten erneut.,de_DE
agentic_commerce.temporarily_unavailable.heading,Connecting apps is temporarily unavailable,en_US
agentic_commerce.temporarily_unavailable.heading,Das Verbinden von Apps ist vorübergehend nicht verfügbar,de_DE
agentic_commerce.temporarily_unavailable.text,Please try again later. Apps you already connected keep their access once this is back.,en_US
agentic_commerce.temporarily_unavailable.text,"Bitte versuchen Sie es später erneut. Bereits verbundene Apps behalten ihren Zugriff, sobald das Verbinden wieder möglich ist.",de_DE
agentic_commerce.apps.title,Connected apps,en_US
agentic_commerce.apps.title,Verbundene Apps,de_DE
agentic_commerce.apps.intro,Apps you've allowed to use your account. Disconnect any you no longer use.,en_US
agentic_commerce.apps.intro,"Apps, denen Sie Zugriff auf Ihr Konto gegeben haben. Trennen Sie alle, die Sie nicht mehr nutzen.",de_DE
agentic_commerce.apps.empty.heading,No apps connected,en_US
agentic_commerce.apps.empty.heading,Keine Apps verbunden,de_DE
agentic_commerce.apps.empty.body,"When you connect an app, such as an AI assistant, it shows up here.",en_US
agentic_commerce.apps.empty.body,"Wenn Sie eine App verbinden, zum Beispiel einen KI-Assistenten, erscheint sie hier.",de_DE
agentic_commerce.apps.label.principal,Acting as,en_US
agentic_commerce.apps.label.principal,Handelt als,de_DE
agentic_commerce.apps.label.store,Store,en_US
agentic_commerce.apps.label.store,Shop,de_DE
agentic_commerce.apps.label.scopes,Can,en_US
agentic_commerce.apps.label.scopes,Darf,de_DE
agentic_commerce.apps.label.last_used,Last used,en_US
agentic_commerce.apps.label.last_used,Zuletzt verwendet,de_DE
agentic_commerce.apps.label.never_used,Not used yet,en_US
agentic_commerce.apps.label.never_used,Noch nicht verwendet,de_DE
agentic_commerce.apps.label.expires,Access ends,en_US
agentic_commerce.apps.label.expires,Zugriff endet am,de_DE
agentic_commerce.apps.disconnect,Disconnect,en_US
agentic_commerce.apps.disconnect,Trennen,de_DE
agentic_commerce.apps.confirm.body,"It loses access right away. To use it again, connect it again from the app.",en_US
agentic_commerce.apps.confirm.body,"Die App verliert sofort den Zugriff. Um sie wieder zu nutzen, verbinden Sie sie erneut über die App.",de_DE
agentic_commerce.apps.disconnected,%app% disconnected,en_US
agentic_commerce.apps.disconnected,%app% wurde getrennt,de_DE
agentic_commerce.redirect.heading,Taking you back to %redirect_host%.,en_US
agentic_commerce.redirect.heading,Sie werden zu %redirect_host% zurückgeleitet.,de_DE
agentic_commerce.redirect.continue,Continue,en_US
agentic_commerce.redirect.continue,Weiter,de_DE
agentic_commerce.apps.disconnect_failed,The app couldn't be disconnected. Try again.,en_US
agentic_commerce.apps.disconnect_failed,Die App konnte nicht getrennt werden. Versuchen Sie es erneut.,de_DE
agentic_commerce.consent.principal.label,Act as,en_US
agentic_commerce.consent.principal.label,Handeln als,de_DE
agentic_commerce.consent.principal.help,The app can never do more than you can as this account.,en_US
agentic_commerce.consent.principal.help,Die App kann nie mehr als Sie mit diesem Konto.,de_DE
agentic_commerce.consent.loopback_redirect_warning,"This app receives the approval on this device (%host%), not on a website.",en_US
agentic_commerce.consent.loopback_redirect_warning,"Diese App erhält die Freigabe auf diesem Gerät (%host%), nicht auf einer Website.",de_DE
agentic_commerce.consent.trust.domain_verified,Identity confirmed by %client_id_host%,en_US
agentic_commerce.consent.trust.domain_verified,Identität bestätigt durch %client_id_host%,de_DE
agentic_commerce.consent.trust.unverified,This app registered itself. Check that you trust %redirect_host%.,en_US
agentic_commerce.consent.trust.unverified,"Diese App hat sich selbst registriert. Prüfen Sie, ob Sie %redirect_host% vertrauen.",de_DE
agentic_commerce.consent.no_scopes,This app has no permissions configured in this shop.,en_US
agentic_commerce.consent.no_scopes,Für diese App sind in diesem Shop keine Berechtigungen eingerichtet.,de_DE
agentic_commerce.scope.agentic-commerce.principal-read,See who you are signed in as,en_US
agentic_commerce.scope.agentic-commerce.principal-read,"Sehen, als wer Sie angemeldet sind",de_DE
agentic_commerce.scope.catalog.read,Browse products and prices,en_US
agentic_commerce.scope.catalog.read,Produkte und Preise ansehen,de_DE
agentic_commerce.scope.cart.read,See your carts,en_US
agentic_commerce.scope.cart.read,Ihre Warenkörbe ansehen,de_DE
agentic_commerce.scope.cart.write,Change your carts,en_US
agentic_commerce.scope.cart.write,Ihre Warenkörbe ändern,de_DE
agentic_commerce.scope.company.read,See your company and business unit,en_US
agentic_commerce.scope.company.read,Ihr Unternehmen und Ihre Geschäftseinheit ansehen,de_DE
agentic_commerce.scope.order.read,See your orders,en_US
agentic_commerce.scope.order.read,Ihre Bestellungen ansehen,de_DE
oauth_code_flow.authorization_code.validation.client_id_required,The authorization code needs a client ID.,en_US
oauth_code_flow.authorization_code.validation.client_id_required,Der Autorisierungscode benötigt eine Client-ID.,de_DE
oauth_code_flow.authorization_code.validation.user_identifier_required,The authorization code needs a user identifier.,en_US
oauth_code_flow.authorization_code.validation.user_identifier_required,Der Autorisierungscode benötigt eine Benutzerkennung.,de_DE
oauth_code_flow.authorization_code.validation.request_application_required,The authorization code needs the requesting application.,en_US
oauth_code_flow.authorization_code.validation.request_application_required,Der Autorisierungscode benötigt die anfragende Anwendung.,de_DE
agentic_commerce.client.validation.client_identifier_required,Enter a client ID.,en_US
agentic_commerce.client.validation.client_identifier_required,Geben Sie eine Client-ID ein.,de_DE
agentic_commerce.client.validation.client_identifier_taken,This client ID is already in use.,en_US
agentic_commerce.client.validation.client_identifier_taken,Diese Client-ID wird bereits verwendet.,de_DE
agentic_commerce.client.validation.client_uri_invalid,Enter a valid https URL for the app website.,en_US
agentic_commerce.client.validation.client_uri_invalid,Geben Sie eine gültige https-URL für die Website der App ein.,de_DE
agentic_commerce.client.validation.criteria_required,"Enter at least one client ID, software ID or redirect host.",en_US
agentic_commerce.client.validation.criteria_required,"Geben Sie mindestens eine Client-ID, Software-ID oder einen Weiterleitungs-Host ein.",de_DE
agentic_commerce.client.validation.logo_uri_invalid,Enter a valid https URL for the app logo.,en_US
agentic_commerce.client.validation.logo_uri_invalid,Geben Sie eine gültige https-URL für das Logo der App ein.,de_DE
agentic_commerce.client.validation.name_required,Enter a name for the app.,en_US
agentic_commerce.client.validation.name_required,Geben Sie einen Namen für die App ein.,de_DE
agentic_commerce.client.validation.not_found,This app is not registered.,en_US
agentic_commerce.client.validation.not_found,Diese App ist nicht registriert.,de_DE
agentic_commerce.client.validation.redirect_host_invalid,Enter a valid redirect host.,en_US
agentic_commerce.client.validation.redirect_host_invalid,Geben Sie einen gültigen Weiterleitungs-Host ein.,de_DE
agentic_commerce.client.validation.redirect_uri_invalid,"Enter a valid redirect URI: https, or http only for this device.",en_US
agentic_commerce.client.validation.redirect_uri_invalid,"Geben Sie eine gültige Weiterleitungs-URI ein: https, oder http nur für dieses Gerät.",de_DE
agentic_commerce.client.validation.redirect_uris_required,Enter at least one redirect URI.,en_US
agentic_commerce.client.validation.redirect_uris_required,Geben Sie mindestens eine Weiterleitungs-URI ein.,de_DE
agentic_commerce.client.validation.scope_ceiling_required,Choose at least one permission the app may ask for.,en_US
agentic_commerce.client.validation.scope_ceiling_required,"Wählen Sie mindestens eine Berechtigung, die die App anfragen darf.",de_DE
agentic_commerce.client.validation.scope_unsupported,This permission is not supported.,en_US
agentic_commerce.client.validation.scope_unsupported,Diese Berechtigung wird nicht unterstützt.,de_DE
agentic_commerce.client.validation.status_unsupported,This app status is not supported.,en_US
agentic_commerce.client.validation.status_unsupported,Dieser App-Status wird nicht unterstützt.,de_DE
agentic_commerce.client.validation.trust_level_unsupported,This trust level is not supported.,en_US
agentic_commerce.client.validation.trust_level_unsupported,Diese Vertrauensstufe wird nicht unterstützt.,de_DE
agentic_commerce.consent.authorization_code_not_issued,The app could not be connected. Try again.,en_US
agentic_commerce.consent.authorization_code_not_issued,Die App konnte nicht verbunden werden. Versuchen Sie es erneut.,de_DE
agentic_commerce.consent.usage.not_usable,This connection can no longer be used.,en_US
agentic_commerce.consent.usage.not_usable,Diese Verbindung kann nicht mehr verwendet werden.,de_DE
agentic_commerce.consent.validation.authorization_request_invalid,This request is no longer valid. Go back to the app and start again.,en_US
agentic_commerce.consent.validation.authorization_request_invalid,Diese Anfrage ist nicht mehr gültig. Gehen Sie zurück zur App und starten Sie erneut.,de_DE
agentic_commerce.consent.validation.customer_not_found,Your account could not be found.,en_US
agentic_commerce.consent.validation.customer_not_found,Ihr Konto wurde nicht gefunden.,de_DE
agentic_commerce.consent.validation.duration_unsupported,Choose one of the offered durations.,en_US
agentic_commerce.consent.validation.duration_unsupported,Wählen Sie eine der angebotenen Laufzeiten.,de_DE
agentic_commerce.consent.validation.exactly_one_selector_required,Choose exactly one connection to disconnect.,en_US
agentic_commerce.consent.validation.exactly_one_selector_required,Wählen Sie genau eine Verbindung zum Trennen.,de_DE
agentic_commerce.consent.validation.not_active,This connection is no longer active.,en_US
agentic_commerce.consent.validation.not_active,Diese Verbindung ist nicht mehr aktiv.,de_DE
agentic_commerce.consent.validation.not_found,This connection could not be found.,en_US
agentic_commerce.consent.validation.not_found,Diese Verbindung wurde nicht gefunden.,de_DE
agentic_commerce.consent.validation.principal_not_found,You can no longer act as this account.,en_US
agentic_commerce.consent.validation.principal_not_found,Sie können nicht mehr mit diesem Konto handeln.,de_DE
agentic_commerce.consent.validation.revoked_by_unsupported,This connection cannot be disconnected this way.,en_US
agentic_commerce.consent.validation.revoked_by_unsupported,Diese Verbindung kann so nicht getrennt werden.,de_DE
agentic_commerce.consent.validation.scope_not_grantable,You cannot allow this permission.,en_US
agentic_commerce.consent.validation.scope_not_grantable,Sie können diese Berechtigung nicht erteilen.,de_DE
agentic_commerce.consent.validation.scope_required,Allow at least one permission.,en_US
agentic_commerce.consent.validation.scope_required,Erlauben Sie mindestens eine Berechtigung.,de_DE
agentic_commerce.consent.validation.status_transition_unsupported,This connection cannot be changed this way.,en_US
agentic_commerce.consent.validation.status_transition_unsupported,Diese Verbindung kann so nicht geändert werden.,de_DE
agentic_commerce.consent.validation.store_not_found,This store is not available.,en_US
agentic_commerce.consent.validation.store_not_found,Dieser Shop ist nicht verfügbar.,de_DE
agentic_commerce.consent.validation.amount_positive,Enter an amount greater than zero.,en_US
agentic_commerce.consent.validation.amount_positive,Geben Sie einen Betrag größer als null ein.,de_DE
agentic_commerce.consent.validation.period_required,Choose a period.,en_US
agentic_commerce.consent.validation.period_required,Wählen Sie einen Zeitraum.,de_DE
```

</details>

2. Import the data:

```bash
console data:import glossary
```

{% info_block warningBox "Verification" %}

Make sure that the configured data has been added to the `spy_glossary_key` and `spy_glossary_translation` tables. For example, the key `agentic_commerce.scope.catalog.read` has an `en_US` and a `de_DE` translation.

{% endinfo_block %}

### 5) Set up behavior

#### Register the Glue Storefront bundle and security firewall

The module has a Symfony bundle. A project must register it, because Glue Storefront does not register it by itself. Without the bundle, the firewall classes, the tools, and the event subscribers are missing.

1. In `config/GlueStorefront/bundles.php`, add the bundle:

**config/GlueStorefront/bundles.php**

```php
<?php

use SprykerFeature\Glue\AgenticCommerce\AgenticCommerceBundle;

return [
    // ...
    AgenticCommerceBundle::class => ['all' => true],
];
```

Add the bundle before `McpBundle::class`, if your file lists it.

2. In `config/GlueStorefront/packages/security.php`, add a firewall for the tokens of AI assistants. It must be before the `main` firewall:

**config/GlueStorefront/packages/security.php**

```php
<?php

use SprykerFeature\Glue\AgenticCommerce\Security\AgenticCommerceAccessDeniedHandler;
use SprykerFeature\Glue\AgenticCommerce\Security\AgenticCommerceAuthenticationEntryPoint;
use SprykerFeature\Glue\AgenticCommerce\Security\AgenticCommerceAuthenticator;
use SprykerFeature\Glue\AgenticCommerce\Security\AgenticCommerceDelegatedIdentityProvider;
use SprykerFeature\Glue\AgenticCommerce\Security\AgenticCommerceRequestMatcher;
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConfig;
use Symfony\Config\SecurityConfig;

return static function (SecurityConfig $security): void {
    $security->provider('agentic_commerce_provider')
        ->id(AgenticCommerceDelegatedIdentityProvider::class);

    $security->firewall('agentic_commerce')
        ->requestMatcher(AgenticCommerceRequestMatcher::class)
        ->lazy(false)
        ->stateless(true)
        ->provider('agentic_commerce_provider')
        ->customAuthenticators([AgenticCommerceAuthenticator::class])
        ->entryPoint(AgenticCommerceAuthenticationEntryPoint::class)
        ->accessDeniedHandler(AgenticCommerceAccessDeniedHandler::class);

    // Add the following two rules before the access control rules that already exist.
    $security->accessControl()->path(AgenticCommerceConfig::PUBLIC_PROTOCOL_PATH_PATTERN)->roles(['PUBLIC_ACCESS']);
    $security->accessControl()->requestMatcher(AgenticCommerceRequestMatcher::class)->roles(['IS_AUTHENTICATED']);

    // Keep your existing providers, the `main` firewall, and the other rules.
};
```

The first access control rule keeps the OAuth endpoints and the metadata documents public. The second rule asks for a valid token on every other path of the firewall.

3. Generate the API resources and clear the cache of Glue Storefront:

```bash
composer dump-autoload
console transfer:generate
GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue api:generate
GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue cache:clear
```

{% info_block warningBox "Verification" %}

Call the metadata document of the MCP resource:

```bash
curl https://glue-storefront.mysprykershop.com/.well-known/oauth-protected-resource/mcp
```

Make sure the response is a JSON document that lists `https://glue-storefront.mysprykershop.com/mcp` as the `resource` and the issuer as an authorization server.

Then call `/mcp` without a token:

```bash
curl -i -X POST https://glue-storefront.mysprykershop.com/mcp
```

Make sure the response status is `401` and the `WWW-Authenticate` header names the metadata URL of the protected resource.

{% endinfo_block %}

#### Wire the plugins

Enable the following behaviors by registering the plugins:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| AgenticCommerceAccessTokenValidationExcludedPathPatternProviderPlugin | Excludes the OAuth endpoints and the paths of the protected resources from the Storefront token check. Without it, the Storefront token check runs on calls of AI assistants, and every call answers `401`. | | SprykerFeature\Glue\AgenticCommerce\Plugin\OauthApi |
| AgenticCommerceStoreApplicationPlugin | Finds the store of a call from the store claim of the token. | Add it directly after `StoreApplicationPlugin`. | SprykerFeature\Glue\AgenticCommerce\Plugin\GlueStorefrontApiApplication |
| AgenticCommerceTokenRejectingAccessTokenValidatorPlugin | Makes sure that Storefront apps never accept a token of an AI assistant. | | SprykerFeature\Client\AgenticCommerce\Plugin\Oauth |
| AgenticCommerceAuthorizationCodeOauthRequestGrantTypeConfigurationProviderPlugin | Adds the `authorization_code` grant type for tokens of AI assistants. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth |
| AgenticCommerceRefreshTokenOauthRequestGrantTypeConfigurationProviderPlugin | Adds the `refresh_token` grant type for tokens of AI assistants. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth |
| AgenticCommerceAuthorizationCodeOauthGrantTypeBuilderPlugin | Builds the `authorization_code` grant type. It signs tokens with the key of the feature and binds them to a consent. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth |
| AgenticCommerceRefreshTokenOauthGrantTypeBuilderPlugin | Builds the `refresh_token` grant type. A refresh token works once. Each refresh gives a new refresh token. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth |
| PrincipalAgenticCommerceProtectedResourceProviderPlugin | Declares the resource that answers with the consent, the client, the principal, and the scopes of a token. | | SprykerFeature\Service\AgenticCommerce\Plugin\AgenticCommerce |
| McpAgenticCommerceProtectedResourceProviderPlugin | Declares `/mcp` as a protected resource that only a token of an AI assistant can reach. | | SprykerFeature\Service\AgenticCommerce\Plugin\AgenticCommerce |
| CommerceAgenticCommerceMcpToolScopeProviderPlugin | Tells the feature which scope each MCP tool needs. A tool that is not in this list is refused. | | SprykerFeature\Service\AgenticCommerce\Plugin\AgenticCommerce |
| AgenticCommerceCustomerPrincipalResolverPlugin | Lets the buyer connect an assistant that acts as the customer. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommerceCompanyUserPrincipalResolverPlugin | Lets the buyer connect an assistant that acts as one of the company users of the customer. | Company Account | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommercePrincipalScopeProviderPlugin | Declares the scope `agentic-commerce:principal-read`. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommerceCatalogScopeProviderPlugin | Declares the scope `catalog:read`. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommerceCompanyScopeProviderPlugin | Declares the scope `company:read`. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommerceCartScopeProviderPlugin | Declares the scopes `cart:read` and `cart:write`. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommerceOrderScopeProviderPlugin | Declares the scope `order:read`. | | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce |
| AgenticCommerceBackendGatewayApplicationPlugin | Makes the consent of a call available to the Zed gateway. | Add it after `CurrencyBackendGatewayApplicationPlugin`. | SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Application |
| AgenticCommerceZedRequestMetaDataProviderPlugin | Sends the consent of a call with every Zed request. | | SprykerFeature\Client\AgenticCommerce\Plugin\ZedRequest |
| AgenticCommerceAuthorizationCustomerRedirectStrategyPlugin | After the buyer signs in, sends the buyer back to the consent page of the waiting request. | Add it before the other redirect plugins. | SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage |
| AgenticCommerceCartHandoffCustomerRedirectStrategyPlugin | After the buyer signs in, sends the buyer to the cart hand-off link that the buyer opened before. | Add it before the other redirect plugins. | SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage |
| AgenticCommerceAuthenticationTimeAfterCustomerAuthenticationSuccessPlugin | Records when the buyer signed in with a password. The consent page asks for a recent sign-in. | | SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage |
| AgenticCommerceFramingProtectionEventDispatcherPlugin | Stops other sites from showing the consent page in a frame, and stops browsers from storing it. | | SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher |

Add the Glue Storefront plugins:

**src/Pyz/Glue/OauthApi/OauthApiDependencyProvider.php**

```php
<?php

namespace Pyz\Glue\OauthApi;

use Spryker\Glue\OauthApi\OauthApiDependencyProvider as SprykerOauthApiDependencyProvider;
use SprykerFeature\Glue\AgenticCommerce\Plugin\OauthApi\AgenticCommerceAccessTokenValidationExcludedPathPatternProviderPlugin;

class OauthApiDependencyProvider extends SprykerOauthApiDependencyProvider
{
    /**
     * @return list<\Spryker\Glue\OauthExtension\Dependency\Plugin\AccessTokenValidationExcludedPathPatternProviderPluginInterface>
     */
    protected function getAccessTokenValidationExcludedPathPatternProviderPlugins(): array
    {
        return [
            new AgenticCommerceAccessTokenValidationExcludedPathPatternProviderPlugin(),
        ];
    }
}
```

**src/Pyz/Glue/GlueStorefrontApiApplication/GlueStorefrontApiApplicationDependencyProvider.php**

```php
<?php

namespace Pyz\Glue\GlueStorefrontApiApplication;

use SprykerFeature\Glue\AgenticCommerce\Plugin\GlueStorefrontApiApplication\AgenticCommerceStoreApplicationPlugin;

class GlueStorefrontApiApplicationDependencyProvider extends SprykerGlueStorefrontApiApplicationDependencyProvider
{
    protected function getApplicationPlugins(): array
    {
        return [
            // ...
            new StoreApplicationPlugin(),
            new AgenticCommerceStoreApplicationPlugin(),
            // ...
        ];
    }
}
```

Add the OAuth plugins:

**src/Pyz/Client/Oauth/OauthDependencyProvider.php**

```php
<?php

namespace Pyz\Client\Oauth;

use SprykerFeature\Client\AgenticCommerce\Plugin\Oauth\AgenticCommerceTokenRejectingAccessTokenValidatorPlugin;

class OauthDependencyProvider extends SprykerOauthDependencyProvider
{
    protected function getAccessTokenValidatorPlugins(): array
    {
        return [
            new AgenticCommerceTokenRejectingAccessTokenValidatorPlugin(),
            // ...
        ];
    }
}
```

**src/Pyz/Zed/Oauth/OauthDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Oauth;

use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth\AgenticCommerceAuthorizationCodeOauthGrantTypeBuilderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth\AgenticCommerceAuthorizationCodeOauthRequestGrantTypeConfigurationProviderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth\AgenticCommerceRefreshTokenOauthGrantTypeBuilderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Oauth\AgenticCommerceRefreshTokenOauthRequestGrantTypeConfigurationProviderPlugin;

class OauthDependencyProvider extends SprykerOauthDependencyProvider
{
    protected function getOauthRequestGrantTypeConfigurationProviderPlugins(): array
    {
        return [
            new AgenticCommerceAuthorizationCodeOauthRequestGrantTypeConfigurationProviderPlugin(),
            new AgenticCommerceRefreshTokenOauthRequestGrantTypeConfigurationProviderPlugin(),
            // ...
        ];
    }

    /**
     * @return list<\Spryker\Zed\OauthExtension\Dependency\Plugin\OauthGrantTypeBuilderPluginInterface>
     */
    protected function getOauthGrantTypeBuilderPlugins(): array
    {
        return [
            new AgenticCommerceAuthorizationCodeOauthGrantTypeBuilderPlugin(),
            new AgenticCommerceRefreshTokenOauthGrantTypeBuilderPlugin(),
        ];
    }
}
```

Add the protected resource plugins and the tool scopes to the Service layer. This class does not exist in the core project, so create it:

**src/Pyz/Service/AgenticCommerce/AgenticCommerceDependencyProvider.php**

```php
<?php

namespace Pyz\Service\AgenticCommerce;

use SprykerFeature\Service\AgenticCommerce\AgenticCommerceDependencyProvider as SprykerAgenticCommerceDependencyProvider;
use SprykerFeature\Service\AgenticCommerce\Plugin\AgenticCommerce\CommerceAgenticCommerceMcpToolScopeProviderPlugin;
use SprykerFeature\Service\AgenticCommerce\Plugin\AgenticCommerce\McpAgenticCommerceProtectedResourceProviderPlugin;
use SprykerFeature\Service\AgenticCommerce\Plugin\AgenticCommerce\PrincipalAgenticCommerceProtectedResourceProviderPlugin;

class AgenticCommerceDependencyProvider extends SprykerAgenticCommerceDependencyProvider
{
    /**
     * @return list<\SprykerFeature\Service\AgenticCommerce\Dependency\Plugin\AgenticCommerceProtectedResourceProviderPluginInterface>
     */
    protected function getAgenticCommerceProtectedResourceProviderPlugins(): array
    {
        return [
            new PrincipalAgenticCommerceProtectedResourceProviderPlugin(),
            new McpAgenticCommerceProtectedResourceProviderPlugin(),
        ];
    }

    /**
     * @return list<\SprykerFeature\Service\AgenticCommerce\Dependency\Plugin\AgenticCommerceMcpToolScopeProviderPluginInterface>
     */
    protected function getAgenticCommerceMcpToolScopeProviderPlugins(): array
    {
        return [
            new CommerceAgenticCommerceMcpToolScopeProviderPlugin(),
        ];
    }
}
```

Add the Zed plugins. This class does not exist in the core project, so create it:

**src/Pyz/Zed/AgenticCommerce/AgenticCommerceDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\AgenticCommerce;

use SprykerFeature\Zed\AgenticCommerce\AgenticCommerceDependencyProvider as SprykerAgenticCommerceDependencyProvider;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommerceCartScopeProviderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommerceCatalogScopeProviderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommerceCompanyScopeProviderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommerceCompanyUserPrincipalResolverPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommerceCustomerPrincipalResolverPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommerceOrderScopeProviderPlugin;
use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce\AgenticCommercePrincipalScopeProviderPlugin;

class AgenticCommerceDependencyProvider extends SprykerAgenticCommerceDependencyProvider
{
    /**
     * @return list<\SprykerFeature\Zed\AgenticCommerce\Dependency\Plugin\AgenticCommercePrincipalResolverPluginInterface>
     */
    protected function getAgenticCommercePrincipalResolverPlugins(): array
    {
        return [
            new AgenticCommerceCompanyUserPrincipalResolverPlugin(),
            new AgenticCommerceCustomerPrincipalResolverPlugin(),
        ];
    }

    /**
     * @return list<\SprykerFeature\Zed\AgenticCommerce\Dependency\Plugin\AgenticCommerceScopeProviderPluginInterface>
     */
    protected function getAgenticCommerceScopeProviderPlugins(): array
    {
        return [
            new AgenticCommercePrincipalScopeProviderPlugin(),
            new AgenticCommerceCatalogScopeProviderPlugin(),
            new AgenticCommerceCompanyScopeProviderPlugin(),
            new AgenticCommerceCartScopeProviderPlugin(),
            new AgenticCommerceOrderScopeProviderPlugin(),
        ];
    }
}
```

**src/Pyz/Zed/Application/ApplicationDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Application;

use SprykerFeature\Zed\AgenticCommerce\Communication\Plugin\Application\AgenticCommerceBackendGatewayApplicationPlugin;

class ApplicationDependencyProvider extends SprykerApplicationDependencyProvider
{
    protected function getBackendGatewayApplicationPlugins(): array
    {
        return [
            // ...
            new CurrencyBackendGatewayApplicationPlugin(),
            new AgenticCommerceBackendGatewayApplicationPlugin(),
            // ...
        ];
    }
}
```

**src/Pyz/Client/ZedRequest/ZedRequestDependencyProvider.php**

```php
<?php

namespace Pyz\Client\ZedRequest;

use SprykerFeature\Client\AgenticCommerce\Plugin\ZedRequest\AgenticCommerceZedRequestMetaDataProviderPlugin;

class ZedRequestDependencyProvider extends SprykerZedRequestDependencyProvider
{
    /**
     * @return array<\Spryker\Client\ZedRequestExtension\Dependency\Plugin\MetaDataProviderPluginInterface>
     */
    protected function getMetaDataProviderPlugins(): array
    {
        return [
            // ...
            AgenticCommerceZedRequestMetaDataProviderPlugin::META_DATA_KEY => new AgenticCommerceZedRequestMetaDataProviderPlugin(),
        ];
    }
}
```

Add the Yves plugins:

**src/Pyz/Yves/CustomerPage/CustomerPageDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\CustomerPage;

use SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage\AgenticCommerceAuthenticationTimeAfterCustomerAuthenticationSuccessPlugin;
use SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage\AgenticCommerceAuthorizationCustomerRedirectStrategyPlugin;
use SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage\AgenticCommerceCartHandoffCustomerRedirectStrategyPlugin;

class CustomerPageDependencyProvider extends SprykerCustomerPageDependencyProvider
{
    /**
     * @return array<\SprykerShop\Yves\CustomerPageExtension\Dependency\Plugin\CustomerRedirectStrategyPluginInterface>
     */
    protected function getAfterLoginCustomerRedirectPlugins(): array
    {
        return [
            new AgenticCommerceAuthorizationCustomerRedirectStrategyPlugin(),
            new AgenticCommerceCartHandoffCustomerRedirectStrategyPlugin(),
            // ...
        ];
    }

    /**
     * @return array<\SprykerShop\Yves\CustomerPageExtension\Dependency\Plugin\AfterCustomerAuthenticationSuccessPluginInterface>
     */
    protected function getAfterCustomerAuthenticationSuccessPlugins(): array
    {
        return [
            // ...
            new AgenticCommerceAuthenticationTimeAfterCustomerAuthenticationSuccessPlugin(),
        ];
    }
}
```

**src/Pyz/Yves/EventDispatcher/EventDispatcherDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\EventDispatcher;

use SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher\AgenticCommerceFramingProtectionEventDispatcherPlugin;

class EventDispatcherDependencyProvider extends SprykerEventDispatcherDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\EventDispatcherExtension\Dependency\Plugin\EventDispatcherPluginInterface>
     */
    protected function getEventDispatcherPlugins(): array
    {
        return [
            // ...
            new AgenticCommerceFramingProtectionEventDispatcherPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that the following is true:

- Open the metadata document of the MCP resource again, as in the preceding verification. It still answers with `200`.
- Call a protected resource with a token that Storefront OAuth issued, for example a token of a Storefront customer. The response is `401`. The firewall accepts only tokens of the feature.
- Open `https://www.mysprykershop.com/connect/authorize` without parameters. The shop shows an error page of the authorization request. A `404` page means that the Yves routes are not registered yet, or that the issuer, the authorization endpoint, or the public key is not configured. Do the steps of the frontend section first.

{% endinfo_block %}

#### Set up rate limits

Switch on rate limits for the registration, token, and authorization requests. The limits use `SecurityBlocker`.

1. Add the following configuration to `config/Shared/config_default.php`:

```php
$config[AgenticCommerceConstants::RATE_LIMIT_ENABLED] = true;
```

2. Register the following plugins:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| AgenticCommerceSecurityBlockerConfigurationSettingsExpanderPlugin | Adds the rate limit settings for registration, token, failed token grant, authorization, and metadata requests. | `SecurityBlocker` is installed and configured. | SprykerFeature\Client\AgenticCommerce\Plugin\SecurityBlocker |
| AgenticCommerceAuthorizeRateLimitEventDispatcherPlugin | Counts the requests to the authorization page for each IP address. It answers with status `429` when a caller makes too many requests. | | SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher |

**src/Pyz/Client/SecurityBlocker/SecurityBlockerDependencyProvider.php**

```php
<?php

namespace Pyz\Client\SecurityBlocker;

use SprykerFeature\Client\AgenticCommerce\Plugin\SecurityBlocker\AgenticCommerceSecurityBlockerConfigurationSettingsExpanderPlugin;

class SecurityBlockerDependencyProvider extends SprykerSecurityBlockerDependencyProvider
{
    /**
     * @return list<\Spryker\Client\SecurityBlockerExtension\Dependency\Plugin\SecurityBlockerConfigurationSettingsExpanderPluginInterface>
     */
    protected function getSecurityBlockerConfigurationSettingsExpanderPlugins(): array
    {
        return [
            // ...
            new AgenticCommerceSecurityBlockerConfigurationSettingsExpanderPlugin(),
        ];
    }
}
```

**src/Pyz/Yves/EventDispatcher/EventDispatcherDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\EventDispatcher;

use SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher\AgenticCommerceAuthorizeRateLimitEventDispatcherPlugin;

class EventDispatcherDependencyProvider extends SprykerEventDispatcherDependencyProvider
{
    protected function getEventDispatcherPlugins(): array
    {
        return [
            // ...
            new AgenticCommerceAuthorizeRateLimitEventDispatcherPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that `RATE_LIMIT_ENABLED` is `true`, and that the Redis connection works. Send more requests to `POST /oauth/register` than your limit allows. After the limit, the endpoint refuses the requests.

{% endinfo_block %}

## Install feature frontend

Follow the steps in the following sections to install the Agentic Commerce feature frontend.

### Prerequisites

Install the required features and Glue APIs:

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| Agentic Commerce feature core | {VERSION} | [Install feature core](#install-feature-core) |

### 1) Enable controllers

Register the following route provider on the Storefront:

| PROVIDER | NAMESPACE |
| --- | --- |
| AgenticCommerceRouteProviderPlugin | SprykerFeature\Yves\AgenticCommerce\Plugin\Router |

**src/Pyz/Yves/Router/RouterDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\Router;

use SprykerFeature\Yves\AgenticCommerce\Plugin\Router\AgenticCommerceRouteProviderPlugin;

class RouterDependencyProvider extends SprykerRouterDependencyProvider
{
    /**
     * @return array<\Spryker\Yves\RouterExtension\Dependency\Plugin\RouteProviderPluginInterface>
     */
    protected function getRouteProvider(): array
    {
        return [
            // ...
            new AgenticCommerceRouteProviderPlugin(),
        ];
    }
}
```

The plugin adds the following routes:

| ROUTE | PURPOSE |
| --- | --- |
| `GET /connect/authorize` | Starts the authorization of a client. It checks the request and asks the buyer to sign in. |
| `GET\|POST /connect/consent` | Shows the consent page. The buyer chooses the permissions and the duration, and allows or refuses access. |
| `GET /connect/relogin` | Asks the buyer to sign in again when the last sign-in is too old. |
| `GET /customer/connected-apps` | Lists the apps that the buyer connected. |
| `POST /customer/connected-apps/disconnect` | Lets the buyer disconnect an app. |
| `GET /agentic-commerce/cart-handoff/{token}` | Opens a cart that an AI assistant prepared. |

{% info_block warningBox "Verification" %}

Open `https://www.mysprykershop.com/connect/authorize` in a browser. The shop answers with an error page for an invalid authorization request. It does not answer with `404`.

{% endinfo_block %}

### 2) Set up widgets

Register the following widget to add a link to the buyer's account menu:

| WIDGET | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| AgenticCommerceMenuItemWidget | Adds the menu item that opens the list of connected apps. | SprykerFeature\Yves\AgenticCommerce\Widget |

**src/Pyz/Yves/ShopApplication/ShopApplicationDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\ShopApplication;

use SprykerFeature\Yves\AgenticCommerce\Widget\AgenticCommerceMenuItemWidget;

class ShopApplicationDependencyProvider extends SprykerShopApplicationDependencyProvider
{
    /**
     * @return array<string>
     */
    protected function getGlobalWidgets(): array
    {
        return [
            // ...
            AgenticCommerceMenuItemWidget::class,
        ];
    }
}
```

Then add the widget to the customer navigation template of your project, next to the other menu item widgets. In the core template, this is `customer-navigation.twig` of the `CustomerPage` module:

```twig
{% raw %}{% widget 'AgenticCommerceMenuItemWidget' args [data.activePage] only %}{% endwidget %}{% endraw %}
```

Build the frontend:

```bash
console frontend:yves:build
```

{% info_block warningBox "Verification" %}

Sign in as a customer. Open the customer account. The menu shows the item for connected apps. Open it. The page `/customer/connected-apps` shows the text **No apps connected**.

{% endinfo_block %}

## Register an OAuth client

An AI assistant must be a registered client before a buyer can connect it. In this release, a client registers itself with Dynamic Client Registration (DCR, RFC 7591). Most MCP clients do this on their own after they read the metadata of your shop. You can also register a client by hand to test your setup.

1. Make sure that you did the following:
   - You set `DYNAMIC_CLIENT_REGISTRATION_ENABLED` to `true`.
   - The host of the redirect address of the client is in `DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST`.
   - You set the scopes for self-registered clients, as described in [Set up the configuration](#2-set-up-the-configuration), step 4.

2. Register a test client:

```bash
curl -i -X POST https://glue-storefront.mysprykershop.com/oauth/register \
  -H 'Content-Type: application/json' \
  -d '{
    "client_name": "Test assistant",
    "redirect_uris": ["http://127.0.0.1:33418/callback"],
    "token_endpoint_auth_method": "none",
    "grant_types": ["authorization_code", "refresh_token"],
    "response_types": ["code"],
    "scope": "catalog:read company:read cart:read cart:write order:read"
  }'
```

A client uses an `https` redirect address. A client on the machine of the buyer can use `http` with `127.0.0.1`, `localhost`, or `[::1]`.

{% info_block warningBox "Verification" %}

Make sure the response status is `201` and the body has a `client_id`. Check that the `spy_agentic_commerce_client` table has a row for this client. A client that registered itself has the trust level `unverified`, and the consent page shows this to the buyer.

If the response is `404`, dynamic registration is off or the issuer is not set. If the response is `400` with `invalid_redirect_uri`, the host of the redirect address is not in the allowlist.

{% endinfo_block %}

## Verify the installation end to end

To check the whole flow, connect an MCP client to your shop, as a buyer.

1. Create test data. Use a customer that has a company user and that can sign in with a password. Create a cart for this customer in the shop and add a product to it. A buyer who uses a Single Sign-On login cannot connect an app, because the consent page needs a sign-in with a password.

2. Add the MCP endpoint to an MCP client that supports OAuth and Dynamic Client Registration, for example Claude Code:

```bash
claude mcp add --transport http mysprykershop https://glue-storefront.mysprykershop.com/mcp
```

3. Start the connection in the client. The client does the following:
   1. It calls `/mcp` and gets `401` with the address of the metadata of the protected resource.
   2. It reads the metadata documents and registers itself.
   3. It opens the browser at `https://www.mysprykershop.com/connect/authorize`.

4. In the browser, sign in as the customer. The shop shows the consent page. Check that the page shows the name of the client, the permissions in your glossary text, and the duration choices of 30, 7, and 1 days. Allow access. The browser goes back to the client, and the client stores the tokens.

5. In the client, ask the assistant a question that needs prices, for example about the price and the availability of one product. Check that the assistant calls `search_products` or `get_product`, and that the answer has the name, the SKU, the price, and the availability of the product.

6. Ask the assistant to show the cart. Check that it calls `get_cart` and shows the cart you created in step 1. The assistant can only read the carts of the customer it acts for.

   Ask the assistant to add a second product to the cart. Check that it calls `update_cart` and that the cart in the shop now has the product.

7. Ask the assistant for a link to open the cart. Check that it calls `get_cart_handoff_link` and gives a link in the form `https://www.mysprykershop.com/agentic-commerce/cart-handoff/<token>`.

8. Open the link in the browser. If you are not signed in, the shop asks you to sign in and then opens the cart. Check that the shop shows the cart. The link works only one time and ends after 15 minutes. Open it a second time, and the shop shows the message that the cart cannot be opened.

9. Open `https://www.mysprykershop.com/customer/connected-apps`. Check that the client is in the list. Select **Disconnect**. Ask the assistant for the cart again. Check that the call is refused with `401`.

{% info_block warningBox "Verification" %}

Check the following tables after the preceding steps:

| TABLE | EXPECTED RESULT |
| --- | --- |
| `spy_agentic_commerce_client` | One row for the registered client. |
| `spy_agentic_commerce_consent` | One row for the consent, with the status `revoked` after step 9. |
| `spy_agentic_commerce_consent_event` | Events for the grant and for the revocation. |
| `spy_agentic_commerce_cart_handoff` | One row for the link of step 7. |

{% endinfo_block %}

## Install related features

| NAME | REQUIRED FOR THE CURRENT FEATURE | INSTALLATION GUIDE |
| --- | --- | --- |
| Storefront MCP server | &check; | [Install the Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/install-storefront-mcp-server.html) |
