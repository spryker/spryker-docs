---
title: Install the Agentic Commerce feature
description: Learn how to install the Agentic Commerce feature, so that an AI assistant can act for a buyer in your Spryker shop with the buyer's consent.
last_updated: Dec 10, 2026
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
| AgenticCommerceConstants::CLIENT_ID_METADATA_DOCUMENT_ENABLED | Lets an AI assistant use the URL of its Client ID Metadata Document (CIMD) as its `client_id`, so it does not need to register first. The default is `false`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::CLIENT_ID_METADATA_DOCUMENT_HOST_ALLOWLIST | The hosts that a Client ID Metadata Document URL may have. A client ID on another host is refused before the shop fetches the document. An empty list allows every host. | SprykerFeature\Shared\AgenticCommerce |

**config/Shared/config_default.php**

```php
<?php

use Spryker\Shared\Application\ApplicationConstants;
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConstants;

$config[AgenticCommerceConstants::ISSUER] = 'https://glue-storefront.mysprykershop.com';
$config[AgenticCommerceConstants::MCP_RESOURCE_URI] = 'https://glue-storefront.mysprykershop.com/mcp';
$config[AgenticCommerceConstants::AUTHORIZATION_ENDPOINT] = $config[ApplicationConstants::BASE_URL_YVES] . '/connect/authorize';
$config[AgenticCommerceConstants::PRIVATE_KEY] = str_replace('__LINE__', PHP_EOL, (string)getenv('SPRYKER_AGENTIC_COMMERCE_KEY_PRIVATE'));
$config[AgenticCommerceConstants::PUBLIC_KEY] = str_replace('__LINE__', PHP_EOL, (string)getenv('SPRYKER_AGENTIC_COMMERCE_KEY_PUBLIC'));
$config[AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY] = (string)getenv('SPRYKER_AGENTIC_COMMERCE_REFRESH_TOKEN_ENCRYPTION_KEY');
$config[AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_ENABLED] = true;
$config[AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST] = ['claude.ai', '127.0.0.1', 'localhost'];
$config[AgenticCommerceConstants::CLIENT_ID_METADATA_DOCUMENT_ENABLED] = true;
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

4. Optional: decide which scopes a self-registered client can get. A client is self-registered when it registered with Dynamic Client Registration or uses a Client ID Metadata Document. Without this step, such a client gets no scopes, because the default scope lists of self-registered clients are empty. Extend the Zed configuration class of the feature in your project:

**src/Pyz/Zed/AgenticCommerce/AgenticCommerceConfig.php**

```php
<?php

namespace Pyz\Zed\AgenticCommerce;

use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConfig as SharedAgenticCommerceConfig;
use SprykerFeature\Zed\AgenticCommerce\AgenticCommerceConfig as SprykerAgenticCommerceConfig;

class AgenticCommerceConfig extends SprykerAgenticCommerceConfig
{
    /**
     * @var list<string>
     */
    protected const array SELF_REGISTERED_CLIENT_SCOPE_CEILING = [
        SharedAgenticCommerceConfig::SCOPE_PRINCIPAL_READ,
        SharedAgenticCommerceConfig::SCOPE_COMPANY_READ,
        SharedAgenticCommerceConfig::SCOPE_CATALOG_READ,
        SharedAgenticCommerceConfig::SCOPE_CART_READ,
        SharedAgenticCommerceConfig::SCOPE_CART_WRITE,
        SharedAgenticCommerceConfig::SCOPE_ORDER_READ,
    ];

    /**
     * @return list<string>
     */
    public function getDynamicClientRegistrationDefaultScopeCeiling(): array
    {
        return static::SELF_REGISTERED_CLIENT_SCOPE_CEILING;
    }

    /**
     * @return list<string>
     */
    public function getClientIdMetadataDocumentDefaultScopeCeiling(): array
    {
        return static::SELF_REGISTERED_CLIENT_SCOPE_CEILING;
    }
}
```

The buyer can only allow scopes that are in this list. The buyer can allow fewer scopes, but never more.

5. Marketplace only: name the merchant that stands for the shop itself. A merchant allowlist of a consent then allows a cart item without a merchant reference only when the list has this reference. Add the method to the same class:

```php
public function getShopMerchantReference(): ?string
{
    return 'MER000001';
}
```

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
agentic_commerce.scope.company.read,"See your company, business units and their addresses",en_US
agentic_commerce.scope.company.read,"Ihr Unternehmen, Ihre Geschäftseinheiten und deren Adressen ansehen",de_DE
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
agentic_commerce.scope.order.place,Place orders,en_US
agentic_commerce.scope.order.place,Bestellungen aufgeben,de_DE
agentic_commerce.constraint.order_total_limit,Maximum per order,en_US
agentic_commerce.constraint.order_total_limit,Höchstbetrag pro Bestellung,de_DE
agentic_commerce.constraint.order_total_limit.hint,Your role may order up to %limit%,en_US
agentic_commerce.constraint.order_total_limit.hint,Ihre Rolle darf bis %limit% bestellen,de_DE
agentic_commerce.constraint.order_total_limit.validation.amount_positive,Enter a maximum per order greater than zero.,en_US
agentic_commerce.constraint.order_total_limit.validation.amount_positive,Geben Sie einen Höchstbetrag pro Bestellung größer als null ein.,de_DE
agentic_commerce.constraint.order_total_limit.validation.currency_mismatch,Enter the maximum per order in the currency of the store.,en_US
agentic_commerce.constraint.order_total_limit.validation.currency_mismatch,Geben Sie den Höchstbetrag pro Bestellung in der Währung des Shops ein.,de_DE
agentic_commerce.constraint.order_budget,Budget,en_US
agentic_commerce.constraint.order_budget,Budget,de_DE
agentic_commerce.constraint.order_budget.period.day,per day,en_US
agentic_commerce.constraint.order_budget.period.day,pro Tag,de_DE
agentic_commerce.constraint.order_budget.period.week,per week,en_US
agentic_commerce.constraint.order_budget.period.week,pro Woche,de_DE
agentic_commerce.constraint.order_budget.period.month,per month,en_US
agentic_commerce.constraint.order_budget.period.month,pro Monat,de_DE
agentic_commerce.constraint.order_budget.validation.amount_positive,Enter a budget greater than zero.,en_US
agentic_commerce.constraint.order_budget.validation.amount_positive,Geben Sie ein Budget größer als null ein.,de_DE
agentic_commerce.constraint.order_budget.validation.currency_mismatch,Enter the budget in the currency of the store.,en_US
agentic_commerce.constraint.order_budget.validation.currency_mismatch,Geben Sie das Budget in der Währung des Shops ein.,de_DE
agentic_commerce.constraint.order_budget.validation.period_unsupported,Choose one of the offered periods.,en_US
agentic_commerce.constraint.order_budget.validation.period_unsupported,Wählen Sie einen der angebotenen Zeiträume.,de_DE
agentic_commerce.constraint.merchant_allowlist,Only these sellers,en_US
agentic_commerce.constraint.merchant_allowlist,Nur diese Händler,de_DE
agentic_commerce.constraint.merchant_allowlist.validation.empty,Choose at least one seller.,en_US
agentic_commerce.constraint.merchant_allowlist.validation.empty,Wählen Sie mindestens einen Händler aus.,de_DE
agentic_commerce.constraint.merchant_allowlist.validation.merchant_unavailable,One of the chosen sellers is not available.,en_US
agentic_commerce.constraint.merchant_allowlist.validation.merchant_unavailable,Einer der gewählten Händler ist nicht verfügbar.,de_DE
agentic_commerce.constraint.category_allowlist,Only these categories,en_US
agentic_commerce.constraint.category_allowlist,Nur diese Kategorien,de_DE
agentic_commerce.constraint.category_allowlist.validation.empty,Choose at least one category.,en_US
agentic_commerce.constraint.category_allowlist.validation.empty,Wählen Sie mindestens eine Kategorie aus.,de_DE
agentic_commerce.constraint.category_allowlist.validation.category_unavailable,One of the chosen categories is not available.,en_US
agentic_commerce.constraint.category_allowlist.validation.category_unavailable,Eine der gewählten Kategorien ist nicht verfügbar.,de_DE
agentic_commerce.checkout.consent_inactive,The connection that lets this app place orders is no longer active.,en_US
agentic_commerce.checkout.consent_inactive,"Die Verbindung, über die diese App bestellen darf, ist nicht mehr aktiv.",de_DE
agentic_commerce.checkout.consent_mismatch,This cart does not belong to the account the app is connected to.,en_US
agentic_commerce.checkout.consent_mismatch,"Dieser Warenkorb gehört nicht zu dem Konto, mit dem die App verbunden ist.",de_DE
agentic_commerce.checkout.scope_missing,This app is not allowed to place orders.,en_US
agentic_commerce.checkout.scope_missing,Diese App darf keine Bestellungen aufgeben.,de_DE
agentic_commerce.checkout.no_limit_for_customer,No maximum per order is set for this app.,en_US
agentic_commerce.checkout.no_limit_for_customer,Für diese App ist kein Höchstbetrag pro Bestellung festgelegt.,de_DE
agentic_commerce.checkout.limit_exceeded,This order is above the maximum per order you allowed this app.,en_US
agentic_commerce.checkout.limit_exceeded,"Diese Bestellung liegt über dem Höchstbetrag pro Bestellung, den Sie dieser App erlaubt haben.",de_DE
agentic_commerce.checkout.budget_exceeded,This order would go over the budget you allowed this app.,en_US
agentic_commerce.checkout.budget_exceeded,"Mit dieser Bestellung würde das Budget überschritten, das Sie dieser App erlaubt haben.",de_DE
agentic_commerce.checkout.merchant_not_allowed,This order has products from a merchant you didn't allow this app to order from.,en_US
agentic_commerce.checkout.merchant_not_allowed,"Diese Bestellung enthält Produkte eines Händlers, bei dem Sie dieser App das Bestellen nicht erlaubt haben.",de_DE
agentic_commerce.checkout.category_not_allowed,This order has products from a category you didn't allow this app to order from.,en_US
agentic_commerce.checkout.category_not_allowed,"Diese Bestellung enthält Produkte aus einer Kategorie, bei der Sie dieser App das Bestellen nicht erlaubt haben.",de_DE
agentic_commerce.checkout.delivery_address_not_allowed,"This app can send orders only to the addresses of your business unit.",en_US
agentic_commerce.checkout.delivery_address_not_allowed,Diese App darf nur an die Adressen Ihrer Geschäftseinheit bestellen.,de_DE
agentic_commerce.checkout.requires_approval,This order needs approval before it can be placed.,en_US
agentic_commerce.checkout.requires_approval,"Diese Bestellung muss genehmigt werden, bevor sie aufgegeben werden kann.",de_DE
agentic_commerce.apps.constraint.order_total_limit,Maximum per order: %amount%,en_US
agentic_commerce.apps.constraint.order_total_limit,Höchstbetrag pro Bestellung: %amount%,de_DE
agentic_commerce.apps.constraint.order_budget,Budget: %amount% %period%,en_US
agentic_commerce.apps.constraint.order_budget,Budget: %amount% %period%,de_DE
agentic_commerce.apps.constraint.merchant_allowlist,Sellers: %names%,en_US
agentic_commerce.apps.constraint.merchant_allowlist,Händler: %names%,de_DE
agentic_commerce.apps.constraint.category_allowlist,Categories: %names%,en_US
agentic_commerce.apps.constraint.category_allowlist,Kategorien: %names%,de_DE
agentic_commerce.consent.validation.constraint_required,Fill in this field to allow the permission.,en_US
agentic_commerce.consent.validation.constraint_required,"Füllen Sie dieses Feld aus, um die Berechtigung zu erteilen.",de_DE
agentic_commerce.consent.constraint.requested_removed,"The app asked for this limit. Keep or tighten it, or don't allow access.",en_US
agentic_commerce.consent.constraint.requested_removed,"Die App hat diese Begrenzung angefragt. Behalten oder verschärfen Sie sie, oder erlauben Sie den Zugriff nicht.",de_DE
agentic_commerce.consent.constraint.wider_than_requested,You can only tighten the limits the app asked for.,en_US
agentic_commerce.consent.constraint.wider_than_requested,Sie können die von der App angefragten Begrenzungen nur verschärfen.,de_DE
agentic_commerce.company_apps.title,Connected apps,en_US
agentic_commerce.company_apps.title,Verbundene Apps,de_DE
agentic_commerce.company_apps.intro,"Apps your company's users have allowed to act for them. Revoke the access of any app your company should no longer use.",en_US
agentic_commerce.company_apps.intro,"Apps, die Nutzer Ihres Unternehmens für sich handeln lassen. Entziehen Sie jeder App den Zugriff, die Ihr Unternehmen nicht mehr verwenden soll.",de_DE
agentic_commerce.company_apps.empty,No user of your company has connected an app.,en_US
agentic_commerce.company_apps.empty,Kein Nutzer Ihres Unternehmens hat eine App verbunden.,de_DE
agentic_commerce.company_apps.label.user,User,en_US
agentic_commerce.company_apps.label.user,Nutzer,de_DE
agentic_commerce.company_apps.label.email,Email,en_US
agentic_commerce.company_apps.label.email,E-Mail,de_DE
agentic_commerce.company_apps.label.app,App,en_US
agentic_commerce.company_apps.label.app,App,de_DE
agentic_commerce.company_apps.label.scopes,Can,en_US
agentic_commerce.company_apps.label.scopes,Darf,de_DE
agentic_commerce.company_apps.label.order_limit,Order limit,en_US
agentic_commerce.company_apps.label.order_limit,Bestelllimit,de_DE
agentic_commerce.company_apps.label.actions,Actions,en_US
agentic_commerce.company_apps.label.actions,Aktionen,de_DE
agentic_commerce.company_apps.revoke,Revoke,en_US
agentic_commerce.company_apps.revoke,Entziehen,de_DE
agentic_commerce.company_apps.revoked,Delegated access revoked.,en_US
agentic_commerce.company_apps.revoked,Delegierter Zugriff entzogen.,de_DE
agentic_commerce.company_apps.revoke_failed,The access couldn't be revoked. Try again.,en_US
agentic_commerce.company_apps.revoke_failed,Der Zugriff konnte nicht entzogen werden. Versuchen Sie es erneut.,de_DE
agentic_commerce.company.validation.consent_not_in_company,This delegated access does not belong to your company.,en_US
agentic_commerce.company.validation.consent_not_in_company,Dieser delegierte Zugriff gehört nicht zu Ihrem Unternehmen.,de_DE
agentic_commerce.company.validation.manage_permission_missing,You are not allowed to manage the connected apps of your company.,en_US
agentic_commerce.company.validation.manage_permission_missing,Sie dürfen die verbundenen Apps Ihres Unternehmens nicht verwalten.,de_DE
permission.name.ManageCompanyAgenticCommercePermissionPlugin,Manage the connected apps of the company,en_US
permission.name.ManageCompanyAgenticCommercePermissionPlugin,Verbundene Apps des Unternehmens verwalten,de_DE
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

use Nelmio\CorsBundle\NelmioCorsBundle;
use SprykerFeature\Glue\AgenticCommerce\AgenticCommerceBundle;

return [
    // ...
    NelmioCorsBundle::class => ['all' => true],
    AgenticCommerceBundle::class => ['all' => true],
];
```

Add the bundles before `McpBundle::class`, if your file lists it. The module requires `nelmio/cors-bundle`, so Composer has already installed it.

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

3. Optional: let MCP clients that run in a browser call the shop. Add a CORS rule for the delegated access paths only, so that no other route changes. The rule reads the allowed origins from `GlueStorefrontApiApplicationConstants::GLUE_STOREFRONT_CORS_ALLOW_ORIGIN`, which is the `cors-allow-origin` of the Glue Storefront endpoint in your deploy file. While it is empty, the rule is not added:

**config/GlueStorefront/packages/nelmio_cors.php**

```php
<?php

use Spryker\Shared\Config\Config;
use Spryker\Shared\GlueStorefrontApiApplication\GlueStorefrontApiApplicationConstants;
use SprykerFeature\Service\AgenticCommerce\AgenticCommerceService;
use Symfony\Config\NelmioCorsConfig;

return static function (NelmioCorsConfig $nelmioCors): void {
    $allowOrigin = (string)Config::get(GlueStorefrontApiApplicationConstants::GLUE_STOREFRONT_CORS_ALLOW_ORIGIN, '');

    if ($allowOrigin === '') {
        return;
    }

    $nelmioCors->paths((new AgenticCommerceService())->getDelegatedAccessPathPattern())
        ->allowOrigin(array_map('trim', explode(',', $allowOrigin)))
        ->allowMethods(['GET', 'POST', 'OPTIONS'])
        ->allowHeaders(['Authorization', 'Content-Type'])
        ->exposeHeaders(['WWW-Authenticate'])
        ->maxAge(3600);
};
```

The path pattern follows the declared protected resources. It is read when the container is built, so clear the cache of Glue Storefront after you change the protected resources.

4. Generate the API resources and clear the cache of Glue Storefront:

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
| AgenticCommerceActingCompanyUserZedRequestMetaDataProviderPlugin | Sends the company user of the Storefront session with every Zed request, so that a consent revocation records the company user who caused it. | Company Account | SprykerFeature\Client\AgenticCommerce\Plugin\ZedRequest |
| AgenticCommerceAuthorizationCustomerRedirectStrategyPlugin | After the buyer signs in, sends the buyer back to the consent page of the waiting request. | Add it before the other redirect plugins. | SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage |
| AgenticCommerceCartHandoffCustomerRedirectStrategyPlugin | After the buyer signs in, sends the buyer to the cart hand-off link that the buyer opened before. | Add it before the other redirect plugins. | SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage |
| AgenticCommerceAuthenticationTimeAfterCustomerAuthenticationSuccessPlugin | Records when the buyer signed in with a password. The consent page asks for a recent sign-in. | | SprykerFeature\Yves\AgenticCommerce\Plugin\CustomerPage |
| AgenticCommerceFramingProtectionEventDispatcherPlugin | Stops other sites from showing the consent page in a frame, and stops browsers from storing it. | | SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher |
| KillSwitchEventDispatcherPlugin | While delegated access is switched off for the current store, answers the authorization, consent, and cart hand-off pages with a page that says that connecting apps is temporarily unavailable, and status `503`. The pages for connected apps stay available. | Add it before `AgenticCommerceAuthorizeRateLimitEventDispatcherPlugin`. | SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher |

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

use SprykerFeature\Client\AgenticCommerce\Plugin\ZedRequest\AgenticCommerceActingCompanyUserZedRequestMetaDataProviderPlugin;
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
            AgenticCommerceActingCompanyUserZedRequestMetaDataProviderPlugin::META_DATA_KEY => new AgenticCommerceActingCompanyUserZedRequestMetaDataProviderPlugin(),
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
use SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher\KillSwitchEventDispatcherPlugin;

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
            new KillSwitchEventDispatcherPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that the following is true:

- Open the metadata document of the MCP resource again, as in the preceding verification. It still answers with `200`.
- Call a protected resource with a token that Storefront OAuth issued, for example a token of a Storefront customer. The response is `401`. The firewall accepts only tokens of the feature.
- Open `https://www.mysprykershop.com/connect/authorize` without parameters. The shop shows an error page of the authorization request. A `404` page means that the Yves routes are not registered yet, or that the issuer, the authorization endpoint, or the public key is not configured. Do the steps of the frontend section first.
- Switch delegated access off for a store with `AgenticCommerceClient::disableAgenticCommerce('DE')`, and open `https://www.mysprykershop.com/connect/authorize` again. The shop shows the page that connecting apps is temporarily unavailable, with status `503`. Switch it on again with `AgenticCommerceClient::enableAgenticCommerce('DE')`.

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

#### Set up the company administration of connected apps

A company administrator can see the apps that the company users connected, and revoke them. This needs the Company Account feature.

1. Register the following permission plugin in the Client and the Zed `PermissionDependencyProvider`:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ManageCompanyAgenticCommercePermissionPlugin | The permission to see and revoke the delegated access of the users of the company. | Company Account | SprykerFeature\Shared\AgenticCommerce\Plugin\Permission |

**src/Pyz/Client/Permission/PermissionDependencyProvider.php**

```php
<?php

namespace Pyz\Client\Permission;

use SprykerFeature\Shared\AgenticCommerce\Plugin\Permission\ManageCompanyAgenticCommercePermissionPlugin;

class PermissionDependencyProvider extends SprykerPermissionDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\PermissionExtension\Dependency\Plugin\PermissionPluginInterface>
     */
    protected function getPermissionPlugins(): array
    {
        return [
            // ...
            new ManageCompanyAgenticCommercePermissionPlugin(),
        ];
    }
}
```

**src/Pyz/Zed/Permission/PermissionDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Permission;

use SprykerFeature\Shared\AgenticCommerce\Plugin\Permission\ManageCompanyAgenticCommercePermissionPlugin;

class PermissionDependencyProvider extends SprykerPermissionDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\PermissionExtension\Dependency\Plugin\PermissionPluginInterface>
     */
    protected function getPermissionPlugins(): array
    {
        return [
            // ...
            new ManageCompanyAgenticCommercePermissionPlugin(),
        ];
    }
}
```

2. Give the permission to the administrator role of new companies:

**src/Pyz/Zed/CompanyRole/CompanyRoleConfig.php**

```php
<?php

namespace Pyz\Zed\CompanyRole;

use SprykerFeature\Shared\AgenticCommerce\Plugin\Permission\ManageCompanyAgenticCommercePermissionPlugin;

class CompanyRoleConfig extends SprykerCompanyRoleConfig
{
    /**
     * @return array<string>
     */
    public function getAdminRolePermissionKeys(): array
    {
        return [
            // ...
            ManageCompanyAgenticCommercePermissionPlugin::KEY,
        ];
    }
}
```

3. Synchronize the permission plugins with the `spy_permission` table. `console setup:init-db` does this through the permission installer plugins, such as `SharedCartPermissionInstallerPlugin`:

```bash
console setup:init-db
```

4. Give the permission to the administrator roles of the existing companies. For demo data, append rows like the following to `data/import/common/common/company_role_permission.csv`, and import them:

```csv
Acme_Admin,ManageCompanyAgenticCommercePermissionPlugin,
```

```bash
console data:import company-role-permission
```

{% info_block warningBox "Verification" %}

Make sure the `spy_permission` table has a row with the key `ManageCompanyAgenticCommercePermissionPlugin`, and that the administrator roles of your companies have this permission.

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
| `GET /company/connected-apps` | Lists the apps that the users of the company connected. Only a company user with the `ManageCompanyAgenticCommercePermissionPlugin` permission can open it. |
| `POST /company/connected-apps/revoke` | Lets the company administrator revoke an app of a company user. |
| `GET /agentic-commerce/cart-handoff/{token}` | Opens a cart that an AI assistant prepared. |

{% info_block warningBox "Verification" %}

Open `https://www.mysprykershop.com/connect/authorize` in a browser. The shop answers with an error page for an invalid authorization request. It does not answer with `404`.

{% endinfo_block %}

### 2) Set up widgets

Register the following widgets to add links to the buyer's account menu and to the company menu:

| WIDGET | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| AgenticCommerceMenuItemWidget | Adds the menu item that opens the list of connected apps. | SprykerFeature\Yves\AgenticCommerce\Widget |
| AgenticCommerceCompanyMenuItemWidget | Adds the company menu item that opens the connected apps of the company. It is shown only to a company user with the `ManageCompanyAgenticCommercePermissionPlugin` permission. | SprykerFeature\Yves\AgenticCommerce\Widget |

**src/Pyz/Yves/ShopApplication/ShopApplicationDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\ShopApplication;

use SprykerFeature\Yves\AgenticCommerce\Widget\AgenticCommerceCompanyMenuItemWidget;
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
            AgenticCommerceCompanyMenuItemWidget::class,
        ];
    }
}
```

Then add the widget to the customer navigation template of your project, next to the other menu item widgets. In the core template, this is `customer-navigation.twig` of the `CustomerPage` module:

```twig
{% raw %}{% widget 'AgenticCommerceMenuItemWidget' args [data.activePage] only %}{% endwidget %}{% endraw %}
```

Add the company widget to the company navigation template, next to the other company menu items. In the core template, this is `company-navigation.twig` of the `CompanyPage` module:

```twig
{% raw %}{% widget 'AgenticCommerceCompanyMenuItemWidget' args [data.activePage] only %}{% endwidget %}{% endraw %}
```

Build the frontend:

```bash
console frontend:yves:build
```

{% info_block warningBox "Verification" %}

Sign in as a customer. Open the customer account. The menu shows the item for connected apps. Open it. The page `/customer/connected-apps` shows the text **No apps connected**.

Sign in as a company administrator. The company menu shows the item for connected apps, and the page `/company/connected-apps` opens. A company user without the permission does not see the item.

{% endinfo_block %}

## Register an OAuth client

An AI assistant must be a known client before a buyer can connect it. A client can register itself with Dynamic Client Registration (DCR, RFC 7591), or use the URL of its Client ID Metadata Document (CIMD) as its `client_id` when `CLIENT_ID_METADATA_DOCUMENT_ENABLED` is `true`. Most MCP clients do one of these on their own after they read the metadata of your shop. You can also register a client by hand to test your setup.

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
