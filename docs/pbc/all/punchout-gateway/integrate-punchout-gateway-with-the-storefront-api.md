---
title: Integrate PunchOut Gateway with the Storefront API
description: Enable cXML and OCI PunchOut flows for a headless Spryker shop through the Storefront API.
last_updated: Dec 23, 2026
template: howto-guide-template
related:
  - title: Integrate PunchOut Gateway
    link: docs/pbc/all/punchout-gateway/integrate-punchout-gateway.html
  - title: Project configuration for PunchOut Gateway
    link: docs/pbc/all/punchout-gateway/project-configuration-for-punchout-gateway.html
  - title: Manage PunchOut connections
    link: docs/pbc/all/punchout-gateway/manage-punchout-connections.html
---

<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>

This document describes how to enable PunchOut for a shop with its own frontend, for example, a single-page application. The frontend uses the Storefront API, so the flow does not need Yves.

If your shop uses Yves, follow [Integrate PunchOut Gateway](/docs/pbc/all/punchout-gateway/integrate-punchout-gateway.html) instead. One shop can use both: you select Yves or the Storefront API for each PunchOut connection.

## Prerequisites

Install the required components:

<div class="width-100">

| COMPONENT | MINIMUM VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| PHP | 8.3 | — |
| API Platform for the `GlueStorefront` application | `spryker/api-platform` 1.53.0 | [Integrate API Platform](/docs/integrations/spryker-api/migrate-from-glue-to-api-platform/integrate-api-platform.html) |
| API Platform security | — | [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html) |
| Customer login through the API | `spryker/oauth` 2.22.0, `spryker/oauth-customer-connector` 1.7.0 | [Install the Customer Account Management Glue API](/docs/pbc/all/identity-access-management/latest/install-and-upgrade/install-the-customer-account-management-glue-api.html) |
| Carts API | `spryker/carts-rest-api` 5.25.0 | [Install the Cart Glue API](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/install-glue-api/install-the-cart-glue-api.html) |
| Company users, only if your shop uses the Company Account feature | `spryker/oauth-company-user` 2.6.0, `spryker/company-user-auth-rest-api` 2.4.0 | [Install the Company Account Glue API](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-glue-api/install-the-company-account-glue-api.html) |

</div>

## 1. Install the modules

1. Install the modules using Composer:

```bash
composer require spryker-eco/punchout-gateway:"^1.6.0" spryker/api-platform:"^1.53.0" --update-with-dependencies
```

2. If your shop uses the Company Account feature, also install the modules that put the company user into the access token:

```bash
composer require spryker/company-user-auth-rest-api:"^2.4.0" spryker/company-users-rest-api spryker/business-on-behalf --update-with-dependencies
```

3. If PunchOut Gateway is new in your project, complete these steps of the base guide:
   - [Update Quote configuration](/docs/pbc/all/punchout-gateway/integrate-punchout-gateway.html#update-quote-configuration)
   - [Set up the database schema](/docs/pbc/all/punchout-gateway/integrate-punchout-gateway.html#set-up-the-database-schema)
   - [Register the Quote expander plugin](/docs/pbc/all/punchout-gateway/integrate-punchout-gateway.html#register-the-quote-expander-plugin)

Skip the route, security header, widget, and glossary steps of the base guide. Only Yves uses them. If PunchOut Gateway is already integrated, the Storefront API needs no database change.

## 2. Add the module to the API Platform source directories

API Platform generates resources only from the directories that you list. The default list does not contain `vendor/spryker-eco`, so without this step the PunchOut endpoints return `404`.

Add the directory to your existing list, and keep the other entries:

**config/GlueStorefront/packages/spryker_api_platform.php**

```php
use Symfony\Config\SprykerApiPlatformConfig;

return static function (SprykerApiPlatformConfig $sprykerApiPlatform): void {
    $sprykerApiPlatform->apiTypes(['storefront']);

    $sprykerApiPlatform->sourceDirectories([
        'vendor/spryker',
        'vendor/spryker-feature',
        'vendor/spryker-eco',
        'src/Pyz',
    ]);
};
```

## 3. Register the plugins

API Platform finds the PunchOut endpoints automatically. You register only the following plugins. Add the two company user plugins only if your shop uses the Company Account feature:

<div class="width-100">

| PLUGIN | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| `PunchoutSessionOauthUserProviderPlugin` | Validates the one-time session token and finds the customer. | `SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth` |
| `PunchoutSessionOauthScopeProviderPlugin` | Adds the customer scopes to the access token. | `SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth` |
| `PunchoutSessionOauthRequestGrantTypeConfigurationProviderPlugin` | Adds the `punchout_session` grant type, which issues the access token. | `SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth` |
| `PunchoutIdCompanyUserOauthRequestGrantTypeConfigurationProviderPlugin` | Company Account feature only. Keeps the end of the PunchOut session when the buyer selects another company user. | `SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth` |
| `PunchoutCompanyUserOauthRequestExpanderPlugin` | Company Account feature only. Passes the end of the PunchOut session to the company user request. | `SprykerEco\Client\PunchoutGateway\Plugin\Oauth` |
| `PunchoutRestCartAttributesMapperPlugin` | Adds `isPunchout` and `punchoutProtocol` to the `carts` resource. | `SprykerEco\Glue\PunchoutGateway\Plugin\CartsRestApi` |

</div>

**src/Pyz/Zed/Oauth/OauthDependencyProvider.php**

```php
use SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth\PunchoutIdCompanyUserOauthRequestGrantTypeConfigurationProviderPlugin;
use SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth\PunchoutSessionOauthRequestGrantTypeConfigurationProviderPlugin;
use SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth\PunchoutSessionOauthScopeProviderPlugin;
use SprykerEco\Zed\PunchoutGateway\Communication\Plugin\Oauth\PunchoutSessionOauthUserProviderPlugin;

protected function getUserProviderPlugins(): array
{
    return [
        // ...
        new PunchoutSessionOauthUserProviderPlugin(),
    ];
}

protected function getScopeProviderPlugins(): array
{
    return [
        // ...
        new PunchoutSessionOauthScopeProviderPlugin(),
    ];
}

protected function getOauthRequestGrantTypeConfigurationProviderPlugins(): array
{
    return [
        // ...
        new PunchoutSessionOauthRequestGrantTypeConfigurationProviderPlugin(),
        new PunchoutIdCompanyUserOauthRequestGrantTypeConfigurationProviderPlugin(), // Only with the Company Account feature
    ];
}
```

{% info_block warningBox "Plugin order" %}

If your project registers `Spryker\Zed\OauthCompanyUser\Communication\Plugin\Oauth\IdCompanyUserOauthRequestGrantTypeConfigurationProviderPlugin`, put the PunchOut plugin before it. Otherwise, a PunchOut buyer who selects another company user gets a standard token with a refresh token. The PunchOut session then does not end on time.

{% endinfo_block %}

**src/Pyz/Client/Oauth/OauthDependencyProvider.php**

```php
use SprykerEco\Client\PunchoutGateway\Plugin\Oauth\PunchoutCompanyUserOauthRequestExpanderPlugin;

protected function getOauthRequestExpanderPlugins(): array
{
    return [
        // ...
        new PunchoutCompanyUserOauthRequestExpanderPlugin(), // Only with the Company Account feature
    ];
}
```

**src/Pyz/Glue/CartsRestApi/CartsRestApiDependencyProvider.php**

```php
use SprykerEco\Glue\PunchoutGateway\Plugin\CartsRestApi\PunchoutRestCartAttributesMapperPlugin;

protected function getRestCartAttributesMapperPlugins(): array
{
    return [
        // ...
        new PunchoutRestCartAttributesMapperPlugin(),
    ];
}
```

## 4. Allow requests from the frontend domain

Browsers block API responses when the frontend and the Storefront API have different origins and the API does not allow the frontend. To allow it, add a rule for cross-origin resource sharing (CORS). Skip this step if both use the same origin, or if your frontend calls the API only from its server.

1. Install the bundle:

```bash
composer require nelmio/cors-bundle:"^2.6"
```

2. Register the bundle:

**config/GlueStorefront/bundles.php**

```php
use Nelmio\CorsBundle\NelmioCorsBundle;

return [
    // ...
    NelmioCorsBundle::class => ['all' => true],
];
```

3. Add a rule with the origin of your frontend. The first rule that matches the path applies, so put more specific rules before this one:

**config/GlueStorefront/packages/nelmio_cors.php**

```php
use Symfony\Config\NelmioCorsConfig;

return static function (NelmioCorsConfig $nelmioCors): void {
    $nelmioCors->paths('^/')
        ->allowOrigin(['https://shop.example.com'])
        ->allowMethods(['GET', 'POST', 'PATCH', 'DELETE', 'OPTIONS'])
        ->allowHeaders(['Accept', 'Authorization', 'Content-Type', 'If-Match', 'Store'])
        ->exposeHeaders(['ETag'])
        ->maxAge(3600);
};
```

The rule contains these headers because the frontend uses them:

- `Store` selects the store of a request if your API serves several stores.
- `ETag` and `If-Match` protect a cart from conflicting updates. `PATCH /carts/{cartId}` requires `If-Match` with the `ETag` value of the cart. For details, see [Handle concurrent requests with entity tags in API Platform](/docs/integrations/spryker-api/api-platform/entity-tags.html).

For more information about CORS in Spryker APIs, see [Configure cross-origin resource sharing for Glue API](/docs/integrations/spryker-api/authenticating-and-authorization/configure-cross-origin-resource-sharing-for-glue-api.html).

## 5. Generate code and clear caches

Run the commands in this order:

```bash
# Transfer objects
docker/sdk console transfer:generate

# Class resolver and application caches, so that the new plugins are used
docker/sdk console cache:class-resolver:build
docker/sdk console cache:empty-all

# Back Office: PunchOut settings and the JavaScript of the connection form
docker/sdk console configuration:sync
docker/sdk console frontend:zed:build

# Storefront API resources, container, and routes
docker/sdk cli "GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue api:generate"
docker/sdk cli "GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue cache:clear"
docker/sdk cli "GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue cache:warmup"
```

Make sure that the install recipe of your deployed environments also runs these commands. On these environments, run `cache:warmup` after `api:generate`. Otherwise, the endpoints return `404`. For details, see [Integrate API Platform](/docs/integrations/spryker-api/migrate-from-glue-to-api-platform/integrate-api-platform.html#warm-the-api-platform-router-cache).

{% info_block warningBox "Verification" %}

Make sure that `src/Generated/Api/Storefront/` contains these classes:

- `PunchoutCxmlSetupsStorefrontResource.php`
- `PunchoutOciLoginsStorefrontResource.php`
- `PunchoutSessionsStorefrontResource.php`
- `PunchoutCartTransfersStorefrontResource.php`

Make sure that `CartsStorefrontResource.php` in the same directory has the `isPunchout` property.

{% endinfo_block %}

## 6. Create a connection

1. In the Back Office, go to **Punchout Connections** and create a connection as described in [Manage PunchOut connections](/docs/pbc/all/punchout-gateway/manage-punchout-connections.html#create-a-connection).
2. For **Channel**, select **Storefront API**.
3. In **Frontend start URL**, enter the page of your frontend that starts the PunchOut session, for example, `https://shop.example.com/punchout`. Only `https://` URLs are allowed.
4. For OCI, [add a credential](/docs/pbc/all/punchout-gateway/manage-punchout-connections.html#add-a-credential) for each buyer.

## 7. Verify the integration

1. Start a cXML session. Replace the sender identity, the shared secret, and the email address of an existing customer:

```bash
curl -X POST "https://glue-storefront.mysprykershop.com/punchout-cxml-setup" \
  -H "Content-Type: text/xml" \
  -d '<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE cXML SYSTEM "http://xml.cxml.org/schemas/cXML/1.2.014/cXML.dtd">
<cXML payloadID="1@buyer.example.com" timestamp="2026-12-23T10:00:00+00:00">
  <Header>
    <From><Credential domain="NetworkID"><Identity>buyer</Identity></Credential></From>
    <To><Credential domain="NetworkID"><Identity>shop</Identity></Credential></To>
    <Sender>
      <Credential domain="NetworkID">
        <Identity>{sender_identity}</Identity>
        <SharedSecret>{shared_secret}</SharedSecret>
      </Credential>
      <UserAgent>curl</UserAgent>
    </Sender>
  </Header>
  <Request>
    <PunchOutSetupRequest operation="create">
      <BuyerCookie>test-1</BuyerCookie>
      <Extrinsic name="UserEmail">{customer_email}</Extrinsic>
      <BrowserFormPost><URL>https://eprocurement.example.com/return</URL></BrowserFormPost>
    </PunchOutSetupRequest>
  </Request>
</cXML>'
```

The response has the status `200`. Its `StartPage` URL is your frontend start URL with the `session` query parameter.

2. Within 60 seconds, exchange the value of `session` for an access token:

```bash
curl -X POST "https://glue-storefront.mysprykershop.com/punchout-sessions" \
  -H "Content-Type: application/vnd.api+json" \
  -H "Accept: application/vnd.api+json" \
  -d '{"data":{"type":"punchout-sessions","attributes":{"sessionToken":"{session}"}}}'
```

The response has the status `201` and contains `accessToken` and `cartId`.

3. Get the PunchOut cart:

```bash
curl "https://glue-storefront.mysprykershop.com/carts/{cartId}" \
  -H "Authorization: Bearer {accessToken}" \
  -H "Accept: application/vnd.api+json"
```

The response contains `"isPunchout": true` and `"punchoutProtocol": "cxml"`.

## How the solution works

PunchOut lets a buyer shop from their eProcurement system. The buyer opens your shop from that system, fills a cart, and sends the cart back. The order is then created in the eProcurement system.

In a headless shop, the Storefront API handles the protocols, and your frontend handles the pages:

1. The eProcurement system calls the cXML or OCI endpoint of the Storefront API.
2. The API finds the connection, authenticates the request, and creates a cart and a one-time session token. It answers with the frontend start URL and the token: `https://shop.example.com/punchout?session={token}`.
3. The browser of the buyer opens this URL.
4. The frontend exchanges the session token for a customer access token and the ID of the PunchOut cart.
5. The buyer shops. The frontend uses the standard `carts` and `cart-items` resources.
6. The frontend gets the transfer form data from the API and submits the form from the browser to the eProcurement system.

### Endpoints

<div class="width-100">

| ENDPOINT | CALLED BY | RESULT |
| --- | --- | --- |
| `POST /punchout-cxml-setup` or `POST /punchout-cxml-setup/{connectionSlug}` | eProcurement system | cXML document with the start URL. The sender identity selects the connection. |
| `POST /punchout-gateway/oci/{connectionSlug}` | Browser of the buyer | `302` redirect to the start URL. The request path selects the connection. `GET` returns `405`. |
| `POST /punchout-sessions` | Frontend | `accessToken`, `tokenType`, `expiresIn`, `cartId`, `storeName`, and `protocol`. |
| `GET /carts/{cartId}` | Frontend | The standard cart with `isPunchout` and `punchoutProtocol`. |
| `GET /punchout-cart-transfers/{cartId}` | Frontend | `actionUrl`, `formTarget`, and `fields` of the transfer form. |

</div>

### What the frontend must do

1. Exchange the session token immediately. It is valid for 60 seconds and only for one request. Then remove it from the browser URL.
2. Use `cartId` for all cart requests. If your API serves several stores, send `storeName` in the `Store` header of each request.
3. Get the transfer form data when the buyer returns the cart. For cXML, let the buyer transfer the cart only when it contains items.
4. Create an HTML form with the method `POST` and the action `actionUrl`. Add one hidden input for each entry in `fields`. If `formTarget` has a value, set it as the form target.
5. Submit the form in the browser, and then delete the access token.

The API issues no refresh token. After `expiresIn` seconds, tell the buyer to start again from the eProcurement system.

Your frontend also sets the security headers of its own pages. Set `Referrer-Policy: no-referrer` on the start page to protect the session token. If you use a Content Security Policy, allow the eProcurement system in `form-action`. If the eProcurement system opens the shop in an iframe, also allow it in `frame-ancestors`.

A buyer with more than one company user can select another one through [`POST /company-user-access-tokens`](/docs/pbc/all/identity-access-management/latest/manage-using-glue-api/glue-api-authenticate-as-a-company-user.html). The new token ends at the same time as the PunchOut session.

## Configure the solution

### Connection settings

Set these values for each connection in the Back Office:

<div class="width-100">

| SETTING | PURPOSE |
| --- | --- |
| **Channel** | **Yves** or **Storefront API**. A connection works only through its own channel. |
| **Frontend start URL** | The page that receives the session token. Required for **Storefront API**. |
| **Field mapping** | The source of each field that the shop sends back. See [Field mapping](/docs/pbc/all/punchout-gateway/project-configuration-for-punchout-gateway.html#field-mapping). |
| **Processor Plugin Class** | The class that authenticates the request and finds the customer and the cart. See [PunchOut flow processor plugin](/docs/pbc/all/punchout-gateway/project-configuration-for-punchout-gateway.html#punchout-flow-processor-plugin). |

</div>

**Allow iFrame** controls the headers of Yves pages. It has no effect on the pages of your frontend.

### Back Office settings

In **Configuration > Integrations > PunchOut Gateway**, **Enable Logging** and **Session Token Length** apply to both channels. **Session Start URL Validity** applies only to Yves connections.

### Session and token lifetime

To change the lifetimes for Storefront API connections, override these methods:

<div class="width-100">

| METHOD | DEFAULT | PURPOSE |
| --- | --- | --- |
| `getStorefrontApiSessionTokenValidityInSeconds()` | `60` | How long the frontend can exchange the session token. |
| `getStorefrontApiCustomerTokenTtl()` | `'PT1H'` | How long the PunchOut session lasts, as an ISO 8601 duration. Set it to the average length of a PunchOut session of your buyers. |

</div>

**src/Pyz/Zed/PunchoutGateway/PunchoutGatewayConfig.php**

```php
namespace Pyz\Zed\PunchoutGateway;

use SprykerEco\Zed\PunchoutGateway\PunchoutGatewayConfig as SprykerEcoPunchoutGatewayConfig;

class PunchoutGatewayConfig extends SprykerEcoPunchoutGatewayConfig
{
    public function getStorefrontApiCustomerTokenTtl(): string
    {
        return 'PT2H';
    }
}
```

### Transfer form data

Try field mapping first, because it needs no code. To build the form data in your own code, implement `SprykerEco\Glue\PunchoutGateway\Dependency\Plugin\PunchoutFormHandlerPluginInterface`. The API uses the first plugin whose `isApplicable()` method returns `true`, so register your plugin before the default ones:

**src/Pyz/Glue/PunchoutGateway/PunchoutGatewayDependencyProvider.php**

```php
namespace Pyz\Glue\PunchoutGateway;

use Pyz\Glue\PunchoutGateway\Plugin\PunchoutGateway\CustomPunchoutFormHandlerPlugin;
use SprykerEco\Glue\PunchoutGateway\PunchoutGatewayDependencyProvider as SprykerEcoPunchoutGatewayDependencyProvider;

class PunchoutGatewayDependencyProvider extends SprykerEcoPunchoutGatewayDependencyProvider
{
    protected function getPunchoutFormHandlerPlugins(): array
    {
        return [
            new CustomPunchoutFormHandlerPlugin(),
            ...parent::getPunchoutFormHandlerPlugins(),
        ];
    }
}
```

The form handler plugins of Yves are a separate list. They have no effect on the Storefront API. After you change this list, clear the class resolver and Storefront API caches as described in [step 5](#generate-code-and-clear-caches).

## Troubleshooting

<div class="width-100">

| SYMPTOM | CAUSE |
| --- | --- |
| `404` on all PunchOut endpoints | The resources are not generated, or the router cache is older than the resources. Check step 2, and then repeat step 5. |
| `401` on the cXML or OCI endpoint | The credentials are wrong, the customer does not exist, the connection is not active, or its channel is not **Storefront API**. Enable logging to see the reason. |
| `401` with the code `4801` on `/punchout-sessions` | The session token is expired, used, or unknown. If a new token also fails, check the `Oauth` plugins in step 3. |
| `404` with the code `4802` on `/punchout-cart-transfers/{cartId}` | The cart does not exist or belongs to another customer. |
| `422` with the code `4803` on `/punchout-cart-transfers/{cartId}` | The cart does not belong to a PunchOut session, no form handler plugin supports it, or it is an empty cXML cart. |
| `isPunchout` is missing or empty in the cart | `PunchoutRestCartAttributesMapperPlugin` is not registered, or the resources are not generated again. |
| The browser reports a CORS error, but `curl` works | The CORS rule in step 4 is missing or has a different origin. |

</div>
