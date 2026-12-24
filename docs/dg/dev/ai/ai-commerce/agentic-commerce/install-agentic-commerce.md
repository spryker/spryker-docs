---
title: Install the Agentic Commerce feature
description: Learn how to install the Agentic Commerce feature, so that an AI assistant can act for a buyer in your Spryker shop with the buyer's consent.
last_updated: Dec 22, 2026
template: feature-installation-guide-template
label: early-access
keywords: ai, agentic commerce, mcp, model context protocol, oauth, delegated access, consent, cart hand-off, agent, install
related:
  - title: Use and test the Agentic Commerce feature
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/use-and-test-agentic-commerce.html
  - title: Agentic Commerce
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html
  - title: Extend and configure Agentic Commerce
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/extend-agentic-commerce.html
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

<div class="width-100">

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | [Install the Spryker Core feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-spryker-core-feature.html) |
| Customer Account Management | {{page.release_tag}} | [Install the Customer Account Management feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-customer-account-management-feature.html) |
| Multi-Cart | {{page.release_tag}} | [Install the Multiple Carts feature](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/install-features/install-the-multiple-carts-feature.html) |
| Company Account | {{page.release_tag}} | [Install the Company Account feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-company-account-feature.html) |
| Storefront MCP server | not versioned | [Install the Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/install-storefront-mcp-server.html) |

</div>

In addition, check the following:

- Glue Storefront is based on API Platform, and `spryker/api-platform` is installed. Without it, Glue Storefront does not find the resources of the feature.
- Yves, Glue Storefront, and Zed use the same configuration files, so that they read the same keys.
- The shop is reachable over HTTPS. The Glue Storefront host and the Yves host must each have their own domain name. In the examples of this document, they are `glue-storefront.mysprykershop.com` and `www.mysprykershop.com`.

### 1) Install the required modules

Install the required modules using Composer:

```bash
composer require spryker-feature/agentic-commerce:"^0.15.0" --update-with-dependencies
```

If your project uses the AgentPage module, update it to version 1.30.1 or higher. Before this version, the agent login takes over the cart hand-off links of the feature:

```bash
composer update spryker-shop/agent-page:"^1.30.1"
```

{% info_block warningBox "Verification" %}

Make sure the following module has been installed:

<div class="width-100">

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| AgenticCommerce | vendor/spryker-feature/agentic-commerce/src/SprykerFeature/AgenticCommerce |

</div>

{% endinfo_block %}

### 2) Set up the configuration

The feature signs the access tokens of the AI assistant with a key pair and encrypts the refresh tokens with an encryption key. For production, create a separate private key, public key, and encryption key for the feature. Separate keys are recommended, but the feature does not require them. The feature does not check that the keys differ from your Storefront OAuth keys. For a check, see [Key separation check](/docs/dg/dev/ai/ai-commerce/agentic-commerce/extend-agentic-commerce.html#key-separation-check).

- **Key pair:** When the feature has its own key pair, the signature alone keeps the tokens apart: a Storefront token never works as a token of an AI assistant, and a token of an AI assistant never works as a Storefront token. You can also replace the keys of the feature without signing out the buyers of your Storefront. In a demo shop, a test environment, or local development, you can instead reuse the key pair that the Storefront OAuth setup of the same environment uses. Then only `AgenticCommerceTokenRejectingAccessTokenValidatorPlugin` keeps tokens of AI assistants out of your Storefront APIs, and a leaked key of the feature also exposes your Storefront.
- **Encryption key:** In a demo shop, a test environment, or local development, you can reuse `OauthConstants::ENCRYPTION_KEY` of the same environment. The Storefront refresh grant refuses a refresh token of an AI assistant, because the token belongs to another client. When the feature has its own key, the Storefront cannot even read such a token, a leaked key of the feature does not expose the refresh tokens of your Storefront, and you can replace the key of the feature without signing out the buyers of your Storefront.

1. Generate a key pair and an encryption key for each production environment, and for every other environment that does not reuse its Storefront keys:

```bash
openssl genrsa -out agentic_commerce_private.key 2048
openssl rsa -in agentic_commerce_private.key -pubout -out agentic_commerce_public.key
```

Generate the encryption key. The command prints the key:

```bash
openssl rand -base64 32
```

{% info_block errorBox "Keep the keys secret" %}

Generate separate keys for each production environment. Never copy a key from an example, from the repository of a demo shop, from another project, or from another environment. The only existing keys that you can reuse are the Storefront keys of the same environment, and only outside production. Never commit the keys to your repository. Pass them to the shop as described in the next step.

{% endinfo_block %}

2. Pass the keys to each environment as environment variables. The configuration in the next step reads these variables:

<div class="width-100">

| VARIABLE | VALUE |
| --- | --- |
| SPRYKER_AGENTIC_COMMERCE_KEY_PRIVATE | The content of `agentic_commerce_private.key` in one line. |
| SPRYKER_AGENTIC_COMMERCE_KEY_PUBLIC | The content of `agentic_commerce_public.key` in one line. |
| SPRYKER_AGENTIC_COMMERCE_REFRESH_TOKEN_ENCRYPTION_KEY | The encryption key that `openssl rand` printed. |

</div>

An environment variable holds one line, but a key file has many. Print each key file as one line, with the text `__LINE__` in place of each line break. The configuration turns `__LINE__` into line breaks again:

```bash
awk 'NR > 1 { printf "__LINE__" } { printf "%s", $0 }' agentic_commerce_private.key
awk 'NR > 1 { printf "__LINE__" } { printf "%s", $0 }' agentic_commerce_public.key
```

The variable names are not fixed. The feature reads the keys only from `AgenticCommerceConstants::PRIVATE_KEY`, `AgenticCommerceConstants::PUBLIC_KEY`, and `AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY`. You can use your own variable names, or another source for the values, and set these constants in your configuration.

How you set the variables depends on where the shop runs:

- **Spryker Cloud Commerce OS:** Variables that start with `SPRYKER_` are reserved and maintained by Spryker in the Parameter Store of the environment, see [Reserved variables](/docs/ca/dev/add-variables-in-the-parameter-store.html#reserved-variables). You cannot create them yourself. To use the variables above, ask Spryker to set them for your environment. To manage the keys yourself, use your own variable names without the `SPRYKER_` prefix, add them as secrets as described in [Add secrets to all resource types](/docs/ca/dev/add-variables-in-the-parameter-store.html#add-secrets-to-all-resource-types), and read them in your configuration, for example with `getenv('MY_PROJECT_AGENTIC_COMMERCE_KEY_PRIVATE')`. The name of the parameter is `/{project}/{environment}/secret/common/public/{variable_name}`, and its type is **SecureString**. Then run the deploy pipeline of the environment, so that the applications get the variables.
- **Self-hosted:** Set the variables for the application containers with the secret store of your platform, for example Kubernetes Secrets or the secret variables of your deployment pipeline. Then deploy or restart the applications.
- **Local development:** Use keys that you generated only for your machine, or reuse the Storefront keys of your local environment. Set the variables in a deploy file that you do not commit.

Do not add the keys under `image: environment:` in a deploy file that you commit: everyone who can read the repository can then read the keys.

After you replace a key on an environment, every connected AI assistant must connect again.

3. Add the following configuration to `config/Shared/config_default.php`. The host names are examples:

<div class="width-100">

| CONFIGURATION | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| AgenticCommerceConstants::ISSUER | The base URL of Glue Storefront. The token endpoint, the revocation endpoint, and the metadata documents follow from this URL. While it is empty, the OAuth endpoints answer `404`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::MCP_RESOURCE_URI | The URL of the MCP endpoint: the Glue Storefront URL followed by `/mcp`. Do not end it with `/`. While it is empty, the MCP endpoint does not accept tokens of AI assistants. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::AUTHORIZATION_ENDPOINT | The full URL of the page on the Yves host where the buyer allows or refuses access: `/connect/authorize`. While it is empty, the OAuth endpoints answer `404`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::PRIVATE_KEY | The private key in PEM format. Zed signs the access tokens with it. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::PUBLIC_KEY | The public key in PEM format. Glue Storefront checks the access tokens with it. Use a separate key pair for the feature in production. Outside production, you can reuse the key pair of the Storefront OAuth setup. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY | The base64-encoded key that encrypts the refresh tokens. Use a separate key for the feature in production. Outside production, you can reuse `OauthConstants::ENCRYPTION_KEY`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_ENABLED | Switches `POST /oauth/register` on, so that an AI assistant can register itself as a client. The default is `false`. You need it for the steps in [Register an OAuth client](#register-an-oauth-client). | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST | The host names that a registering client may use in its redirect addresses. A client that uses another host is refused. An empty list refuses all hosts. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::CLIENT_ID_METADATA_DOCUMENT_ENABLED | Lets an AI assistant use the URL of its Client ID Metadata Document (CIMD) as its `client_id`, so it does not need to register first. The default is `false`. | SprykerFeature\Shared\AgenticCommerce |
| AgenticCommerceConstants::CLIENT_ID_METADATA_DOCUMENT_HOST_ALLOWLIST | The hosts that a Client ID Metadata Document URL may have. A client ID on another host is refused before the shop fetches the document. An empty list allows every host. | SprykerFeature\Shared\AgenticCommerce |

</div>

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

Glue Storefront builds the address of the authorization page and the cart hand-off links from `ApplicationConstants::BASE_URL_YVES`. Make sure that this value is the public address of the shop in every application, also in Glue Storefront. In an environment that is built with the Docker SDK, the Glue applications do not get the `SPRYKER_FE_HOST` variable. If your configuration builds `BASE_URL_YVES` only from this variable, set it for the Glue applications from another source, for example from the Yves host of the region in your deploy file.

Set these variables on every environment. With an empty refresh token encryption key, the consent page still works, but the token endpoint answers with `server_error`, and no client can connect.

4. The feature keeps its runtime state, such as rate limit counters and cached consent checks, in Redis. By default, it uses the Redis connection of `SecurityBlocker`. To use another connection or another database index, set the `AgenticCommerceConstants::REDIS_*` constants.

A database index usually differs between environments, so read it from an environment variable that the deploy file sets. Without the variable, the feature keeps using the connection of `SecurityBlocker`:

**config/Shared/config_default.php**

```php
if (getenv('SPRYKER_AGENTIC_COMMERCE_REDIS_DATABASE') !== false) {
    $config[AgenticCommerceConstants::REDIS_DATABASE] = (int)getenv('SPRYKER_AGENTIC_COMMERCE_REDIS_DATABASE');
}
```

**deploy.yml**

```yaml
image:
    environment:
        SPRYKER_AGENTIC_COMMERCE_REDIS_DATABASE: 9
```

Set a fixed value in `config_default.php` only when it is the same on every environment.

{% info_block warningBox "Verification" %}

Make sure that the following is true:

- `AgenticCommerceConstants::PRIVATE_KEY` and `AgenticCommerceConstants::PUBLIC_KEY` are a matching pair.
- `AgenticCommerceConstants::REFRESH_TOKEN_ENCRYPTION_KEY` is a base64-encoded key.
- Open `https://glue-storefront.mysprykershop.com/.well-known/oauth-authorization-server` in a browser, or call it with `curl`. The response is a JSON document that has the `issuer`, `token_endpoint`, and `authorization_endpoint` fields. `authorization_endpoint` starts with the public address of the shop and has no port. A `404` response means that the issuer, the authorization endpoint, or the public key is missing, or that the bundle in the next step is not registered yet.

{% endinfo_block %}

5. Optional: decide which scopes a self-registered client can get. A client is self-registered when it registered with Dynamic Client Registration or uses a Client ID Metadata Document. Without this step, such a client gets no scopes, because the default scope lists of self-registered clients are empty. Extend the Zed configuration class of the feature in your project:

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

6. Marketplace only: name the merchant that stands for the shop itself. A merchant allowlist of a consent then allows a cart item without a merchant reference only when the list has this reference. Add the method to the same class:

```php
public function getShopMerchantReference(): ?string
{
    return 'MER000001';
}
```

{% info_block warningBox "Verification" %}

The check for this step is part of [Register an OAuth client](#register-an-oauth-client).

{% endinfo_block %}

7. Optional: change how long a cart hand-off link is valid. By default, a link is valid for 15 minutes. Override the method in `src/Pyz/Zed/AgenticCommerce/AgenticCommerceConfig.php` and return the time in seconds:

```php
public function getCartHandoffLifetimeInSeconds(): int
{
    return 1800;
}
```

### 3) Set up database schema and transfer objects

Apply the database changes and generate the entity and transfer changes:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied by checking your database:

<div class="width-100">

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

</div>

Make sure the following transfer objects have been generated:

<div class="width-100">

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| AgenticCommerceClient | class | created | src/Generated/Shared/Transfer/AgenticCommerceClientTransfer |
| AgenticCommerceConsent | class | created | src/Generated/Shared/Transfer/AgenticCommerceConsentTransfer |
| AgenticCommerceScope | class | created | src/Generated/Shared/Transfer/AgenticCommerceScopeTransfer |
| AgenticCommerceCartHandoffRedeemRequest | class | created | src/Generated/Shared/Transfer/AgenticCommerceCartHandoffRedeemRequestTransfer |

</div>

{% endinfo_block %}

### 4) Add translations

The consent page and the pages for connected apps use glossary keys. The glossary keys of the scopes are the text that the buyer reads next to each permission.

1. The glossary keys are delivered with the AgenticCommerce package. A project can import the glossary from more than one file, for example one file per data import configuration. Find the glossary files that your data import configurations use. The `source` line under each match names a file:

```bash
grep -rn -A1 'data_entity: glossary' data/import
```

2. Append the glossary keys to each of these files. Make sure that each file ends with a line break, so that the first key does not join the last line of the file. For example, the B2B Demo Marketplace uses these glossary files:

```bash
cat vendor/spryker-feature/agentic-commerce/data/import/glossary.csv >> data/import/common/common/glossary.csv
cat vendor/spryker-feature/agentic-commerce/data/import/glossary.csv >> data/import/b2b_common/common/glossary.csv
```

3. Import the data:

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

    // Add the following rules before the access control rules that already exist.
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

Then send an MCP request to `/mcp` without a token. The endpoint checks the token only for a valid MCP request, so the request needs a JSON-RPC body and the MCP headers:

```bash
curl -i -X POST https://glue-storefront.mysprykershop.com/mcp \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -H 'MCP-Protocol-Version: 2026-07-28' \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2026-07-28",
      "capabilities": {},
      "clientInfo": {"name": "installation-check", "version": "1.0"}
    }
  }'
```

Make sure the response status is `401` and the `WWW-Authenticate` header names the metadata URL of the protected resource. A `400` response with a parse error means that the request body did not arrive.

On a local Docker environment, use `http://glue-storefront.eu.spryker.local` instead of `https://glue-storefront.mysprykershop.com`.

{% endinfo_block %}

#### Wire the plugins

Enable the following behaviors by registering the plugins:

<div class="width-100">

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

</div>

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
- Switch delegated access off for a store with `disableAgenticCommerce('DE')` of `AgenticCommerceClient`, as described in [Kill switch](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html#kill-switch). Open `https://www.mysprykershop.com/connect/authorize` again. The shop shows the page that connecting apps is temporarily unavailable, with status `503`. Switch it on again with `enableAgenticCommerce('DE')`.

{% endinfo_block %}

#### Set up rate limits

Switch on rate limits for the registration, token, and authorization requests. The limits use `SecurityBlocker`.

1. Add the following configuration to `config/Shared/config_default.php`:

```php
$config[AgenticCommerceConstants::RATE_LIMIT_ENABLED] = true;
```

2. Register the following plugins:

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| AgenticCommerceSecurityBlockerConfigurationSettingsExpanderPlugin | Adds the rate limit settings for registration, token, failed token grant, authorization, and metadata requests. | `SecurityBlocker` is installed and configured. | SprykerFeature\Client\AgenticCommerce\Plugin\SecurityBlocker |
| AgenticCommerceAuthorizeRateLimitEventDispatcherPlugin | Counts the requests to the authorization page for each IP address. It answers with status `429` when a caller makes too many requests. | | SprykerFeature\Yves\AgenticCommerce\Plugin\EventDispatcher |

</div>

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

Make sure that `RATE_LIMIT_ENABLED` is `true`, and that the Redis connection works. Send more requests to `POST /oauth/register` than your limit allows. By default, this is 10 registrations in one hour. After the limit, the endpoint refuses the requests with status `429` and a `Retry-After` header. By default, it refuses them for one hour, so do this check on a test environment.

{% endinfo_block %}

#### Set up the company administration of connected apps

A company administrator can see the apps that the company users connected, and revoke them. This needs the Company Account feature.

1. Register the following permission plugin in the Client and the Zed `PermissionDependencyProvider`:

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ManageCompanyAgenticCommercePermissionPlugin | The permission to see and revoke the delegated access of the users of the company. | Company Account | SprykerFeature\Shared\AgenticCommerce\Plugin\Permission |

</div>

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

<div class="width-100">

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| Agentic Commerce feature core | ^0.15.0 | [Install feature core](#install-feature-core) |

</div>

### 1) Enable controllers

Register the following route provider on the Storefront:

<div class="width-100">

| PROVIDER | NAMESPACE |
| --- | --- |
| AgenticCommerceRouteProviderPlugin | SprykerFeature\Yves\AgenticCommerce\Plugin\Router |

</div>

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

<div class="width-100">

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

</div>

{% info_block warningBox "Verification" %}

Open `https://www.mysprykershop.com/connect/authorize` in a browser. The shop answers with an error page for an invalid authorization request. It does not answer with `404`.

{% endinfo_block %}

### 2) Set up widgets

Register the following widgets to add links to the buyer's account menu and to the company menu:

<div class="width-100">

| WIDGET | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| AgenticCommerceMenuItemWidget | Adds the menu item that opens the list of connected apps. | SprykerFeature\Yves\AgenticCommerce\Widget |
| AgenticCommerceCompanyMenuItemWidget | Adds the company menu item that opens the connected apps of the company. It is shown only to a company user with the `ManageCompanyAgenticCommercePermissionPlugin` permission. | SprykerFeature\Yves\AgenticCommerce\Widget |

</div>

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

## Endpoints

The feature exposes its OAuth endpoints and its tools as Storefront API resources of Glue Storefront. The module delivers the resource schemas in `resources/api/storefront/`, and API Platform finds them as soon as the module is installed. Until `AgenticCommerceConstants::ISSUER`, `AUTHORIZATION_ENDPOINT`, and `PUBLIC_KEY` are set, the OAuth endpoints and the metadata documents answer `404`.

<div class="width-100">

| RESOURCE | ENDPOINT | PURPOSE |
| --- | --- | --- |
| `oauth-tokens` | `POST /oauth/token` | Gives an access token and a refresh token for an authorization code or a refresh token. |
| `oauth-revocations` | `POST /oauth/revoke` | Revokes a refresh token and the consent behind it. |
| `oauth-registrations` | `POST /oauth/register` | Lets an AI assistant register itself as a client. It answers `404` until `DYNAMIC_CLIENT_REGISTRATION_ENABLED` is `true`. |
| `oauth-authorization-server-metadata` | `GET /.well-known/oauth-authorization-server` | The metadata of the authorization server. |
| `oauth-protected-resource-metadata` | `GET /.well-known/oauth-protected-resource/{resource path}` | The metadata of a protected resource, for example `/.well-known/oauth-protected-resource/mcp`. |
| `agentic-commerce-principals` | `GET /agentic-commerce/principals` | The consent, the client, the principal, and the scopes of the calling token. It needs the scope `agentic-commerce:principal-read`. |
| `agentic-commerce-tools` | Tools on `/mcp` | The MCP tools. The routes under `/agentic-commerce/tools/` are not part of the API and always answer `401`. To add a tool, see [Add an MCP tool](/docs/dg/dev/ai/ai-commerce/agentic-commerce/extend-agentic-commerce.html#add-an-mcp-tool). |

</div>

The feature also adds the Yves pages for the consent, the cart hand-off, and the connected apps. An MCP client that runs in a browser calls Glue Storefront from another origin. For this case, the module requires `nelmio/cors-bundle` (version `^2.6.0`), and you add a CORS rule as described in [Register the Glue Storefront bundle and security firewall](#register-the-glue-storefront-bundle-and-security-firewall).

## Register an OAuth client

An AI assistant must be a known client before a buyer can connect it. A client can register itself with Dynamic Client Registration (DCR, RFC 7591), or use the URL of its Client ID Metadata Document (CIMD) as its `client_id` when `CLIENT_ID_METADATA_DOCUMENT_ENABLED` is `true`. Most MCP clients do one of these on their own after they read the metadata of your shop. You can also register a client by hand to test your setup.

1. Make sure that you did the following:
   - You set `DYNAMIC_CLIENT_REGISTRATION_ENABLED` to `true`.
   - The host of the redirect address of the client is in `DYNAMIC_CLIENT_REGISTRATION_REDIRECT_HOST_ALLOWLIST`.
   - You set the scopes for self-registered clients, as described in [Set up the configuration](#2-set-up-the-configuration), step 5.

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

<div class="width-100">

| TABLE | EXPECTED RESULT |
| --- | --- |
| `spy_agentic_commerce_client` | One row for the registered client. |
| `spy_agentic_commerce_consent` | One row for the consent, with the status `revoked` after step 9. |
| `spy_agentic_commerce_consent_event` | Events for the grant and for the revocation. |
| `spy_agentic_commerce_cart_handoff` | One row for the link of step 7. |

</div>

{% endinfo_block %}

## Install related features

<div class="width-100">

| NAME | REQUIRED FOR THE CURRENT FEATURE | INSTALLATION GUIDE |
| --- | --- | --- |
| Storefront MCP server | &check; | [Install the Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/install-storefront-mcp-server.html) |

</div>
