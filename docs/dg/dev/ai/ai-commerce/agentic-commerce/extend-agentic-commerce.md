---
title: Extend and configure Agentic Commerce
description: Learn how to add an MCP tool to the Agentic Commerce feature, configure the limits of the tools, use the plugin extension points, and test your changes.
last_updated: Dec 22, 2026
template: howto-guide-template
label: early-access
keywords: ai, agentic commerce, mcp, model context protocol, tool, scope, plugin, extension point, housekeeping, codeception, extend
related:
  - title: Agentic Commerce
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html
  - title: Install the Agentic Commerce feature
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html
  - title: Use and test the Agentic Commerce feature
    link: docs/dg/dev/ai/ai-commerce/agentic-commerce/use-and-test-agentic-commerce.html
  - title: Add tools to the Storefront MCP server
    link: docs/dg/dev/ai/ai-commerce/storefront-mcp-server/add-tools-to-storefront-mcp-server.html
---

<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>

This document describes how to extend and configure the [Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html) in your project. It explains how to add an MCP tool, how to configure the limits of the tools, which plugin interfaces you can implement, and how to test your changes.

Before you start, [install the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html). The document describes `spryker-feature/agentic-commerce` version 0.15.1.

{% info_block warningBox "Early access" %}

This is an early-access preview. The interface, the configuration, and the package versions can change before the general release.

{% endinfo_block %}

## Add an MCP tool

For the tools that the feature ships, see [MCP tools](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html#mcp-tools). You can add your own tools. A tool of this feature differs from a tool of the plain [Storefront MCP server](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/add-tools-to-storefront-mcp-server.html): it runs under the consent of a buyer, and it needs a scope that the buyer allowed.

### How a tool call runs

Knowing the path of a call helps you to see which parts you must add:

1. The AI client sends `tools/call` to `/mcp` with its access token.
2. `AgenticCommerceMcpToolScopeSubscriber` looks up the tool name in the tool-to-scope map. The map comes from the plugins of `AgenticCommerceMcpToolScopeProviderPluginInterface`. A tool that is not in the map is refused with `403`. A token without the scope of the tool also gets `403`.
3. The MCP server finds the tool as an operation of the Storefront API resource `agentic-commerce-tools`. The operation has an `mcp` section with the tool name, and lists the arguments in `openapiContext.parameters`.
4. `AgenticCommerceToolStorefrontProvider` reads the tool name from the operation, asks `ToolReader` for the PHP class of the tool, and calls `execute()` with the arguments of the call.
5. The tool class reads the data through the existing Storefront API for the buyer, cuts the result down, and returns it.

A tool never reads data on its own. It calls the same Storefront API operation that the shop uses for this principal. This way, prices, carts, and permissions stay in one place.

{% info_block infoBox "Direct calls answer 401" %}

Each tool operation also creates a `GET` route, for example `/agentic-commerce/tools/get-order-status` for the tool in this document. Do not call this route directly. The shop accepts the access token of an AI assistant only on the paths that are declared as protected resources, such as `/mcp`. The tool routes are not declared, so a direct call always gets `401`, even with a valid token. To run a tool, send `tools/call` to `/mcp`.

{% endinfo_block %}

### Choose a scope

Every tool that you add needs exactly one scope. Use one of the scopes that the feature already knows. For the list and the meaning of each scope, see [Scopes](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html#scopes).

The protected resource `/mcp` publishes the scopes that it declares as `scopes_supported`.

If you add a new scope, do the following:

1. Declare the scope with a plugin of `AgenticCommerceScopeProviderPluginInterface`, as described in [Extension points](#extension-points).
2. Add the scope to the `mcp` protected resource. Create a project plugin that extends `McpAgenticCommerceProtectedResourceProviderPlugin`, calls `parent::getProtectedResources()`, and adds the scope to the returned resource with `addScope()`. In `getAgenticCommerceProtectedResourceProviderPlugins()`, replace the plugin of the feature with yours. Do not wire both: a resource that is declared twice causes an `AgenticCommerceConfigurationException`.
3. Add the scope to the scope list of self-registered clients, as described in [Set up the configuration](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#2-set-up-the-configuration), step 5.

Without step 2, the metadata and the `401` answer of `/mcp` do not name the scope, so a client does not know that it must ask for it.

### 1) Implement the tool class

A tool class implements `SprykerFeature\Glue\AgenticCommerce\Tool\ToolInterface`:

<div class="width-100">

| METHOD | PURPOSE |
| --- | --- |
| `getName()` | Returns the tool name, for example `get_order`. The name must match `mcp.name` of the operation in step 3. Tool names are in snake case. Two tools with the same name stop the application with a `LogicException`. |
| `getScope()` | Returns the scope that the tool needs. |
| `execute(array $arguments)` | Runs the tool. It gets the arguments of the call, and returns an `AgenticCommerceToolResultTransfer`. |

</div>

Argument names are in camel case, for example `orderReference`, `cartUuid`, and `removeSkus`. Since version 0.13.0, the feature uses camel case for all tool arguments. Older names, such as `order_reference`, no longer work.

The interface carries the tag `ToolInterface::TAG` (`agentic_commerce.tool`). `ToolReader` collects all tools that have this tag.

The following example is a tool `get_order_status`. It is based on `GetOrderTool`, and it returns only the order reference and the state of each item:

**src/Pyz/Glue/AgenticCommerce/Tool/GetOrderStatusTool.php**

```php
<?php

namespace Pyz\Glue\AgenticCommerce\Tool;

use Generated\Shared\Transfer\AgenticCommerceToolResultTransfer;
use SprykerFeature\Glue\AgenticCommerce\Tool\Safety\ToolResultShaperInterface;
use SprykerFeature\Glue\AgenticCommerce\Tool\StorefrontSubRequestInvokerInterface;
use SprykerFeature\Glue\AgenticCommerce\Tool\ToolAccessGuardInterface;
use SprykerFeature\Glue\AgenticCommerce\Tool\ToolArgumentReaderInterface;
use SprykerFeature\Glue\AgenticCommerce\Tool\ToolInterface;
use SprykerFeature\Glue\AgenticCommerce\Tool\ToolResultFactoryInterface;
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConfig;
use Symfony\Component\HttpFoundation\Request;

class GetOrderStatusTool implements ToolInterface
{
    public const string NAME = 'get_order_status';

    protected const string ARGUMENT_ORDER_REFERENCE = 'orderReference';

    protected const string PATH_ORDER = '/orders/%s';

    protected const array RESULT_SHAPE = [
        'orders' => ['orderReference', 'items' => ['sku', 'state']],
    ];

    public function __construct(
        protected ToolAccessGuardInterface $toolAccessGuard,
        protected StorefrontSubRequestInvokerInterface $storefrontSubRequestInvoker,
        protected ToolArgumentReaderInterface $toolArgumentReader,
        protected ToolResultFactoryInterface $toolResultFactory,
        protected ToolResultShaperInterface $toolResultShaper
    ) {
    }

    public function getName(): string
    {
        return static::NAME;
    }

    public function getScope(): string
    {
        return AgenticCommerceConfig::SCOPE_ORDER_READ;
    }

    /**
     * @param array<string, mixed> $arguments
     */
    public function execute(array $arguments): AgenticCommerceToolResultTransfer
    {
        $this->toolAccessGuard->denyAccessUnlessGranted($this->getScope(), [AgenticCommerceConfig::ROLE_CUSTOMER]);

        $orderReference = $this->toolArgumentReader->findIdentifier($arguments, static::ARGUMENT_ORDER_REFERENCE);

        if ($orderReference === null) {
            return $this->toolResultFactory->createInvalidIdentifierResult(static::ARGUMENT_ORDER_REFERENCE);
        }

        $agenticCommerceToolResultTransfer = $this->storefrontSubRequestInvoker->invoke(
            Request::METHOD_GET,
            sprintf(static::PATH_ORDER, $orderReference),
        );

        if (!$agenticCommerceToolResultTransfer->getOk()) {
            return $agenticCommerceToolResultTransfer;
        }

        return $agenticCommerceToolResultTransfer->setData(
            $this->toolResultShaper->shape($agenticCommerceToolResultTransfer->getData(), static::RESULT_SHAPE),
        );
    }
}
```

The helper classes in the example come with the feature:

<div class="width-100">

| CLASS | PURPOSE |
| --- | --- |
| `ToolAccessGuard` | Throws `AccessDeniedException` when the token does not have the role of the scope, or the role of the principal type. See [Choose the role of the principal](#choose-the-role-of-the-principal). |
| `ToolArgumentReader` | Reads an identifier argument. It accepts only letters, digits, `.`, `_`, and `-`, so an argument cannot change the path of the Storefront API call. |
| `StorefrontSubRequestInvoker` | Calls a Storefront API operation for the principal of the token, in the same process. |
| `ToolResultShaper` | Keeps only the attributes that you name in the shape, and cleans every text value. It turns attribute names into snake case. |
| `ToolResultFactory` | Creates the results for an invalid argument (`400`), a refusal (`422`), and a failed precondition (`412`). |

</div>

Your tool owns its result shape. The example keeps it in the `RESULT_SHAPE` constant and passes it to `ToolResultShaper`. A result shape is a list for each resource type. A name in the list keeps the attribute. A name with a nested list keeps only the listed attributes of a nested object. In the example, the tool keeps the order reference and, of each order item, the SKU and the state.

You write the names in camel case, as the Storefront API sends them. The result of the tool has them in snake case, for example `order_reference`. `ToolResultShaper` also cleans every text value, because shop data such as a product description can carry text that tries to steer the model.

{% info_block warningBox "Personal data" %}

Everything that a tool returns goes to the AI provider of the buyer. Add an attribute to a shape only when the assistant needs it, and never add credentials or personal data that the assistant does not need.

{% endinfo_block %}

{% info_block warningBox "Security" %}

The model decides when to call a tool and which arguments to send. Treat every tool as an entry point that you do not trust:

- Call `ToolAccessGuard::denyAccessUnlessGranted()` first in `execute()`.
- Validate every argument. Use `ToolArgumentReader` for identifiers.
- Return only the attributes that the assistant needs, with `ToolResultShaper`. Everything that a tool returns goes to the AI provider.
- Prefer read-only tools. A tool that changes data, such as `update_cart`, must check preconditions, for example the `etag` of a cart.

{% endinfo_block %}

#### Choose the role of the principal

The scope says what the assistant may do. The role says for which type of principal it may do it. The principal is the account that the assistant acts for: the customer, or one of the company users of the customer. The buyer chooses it on the consent page. For details, see [Actors](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html#actors).

Pass the roles that your tool requires as the second argument of `ToolAccessGuard::denyAccessUnlessGranted()`:

<div class="width-100">

| SECOND ARGUMENT | WHO CAN CALL THE TOOL |
| --- | --- |
| No second argument | Every principal that has the scope. `search_products` and `get_product` use this. |
| `[AgenticCommerceConfig::ROLE_CUSTOMER]` | Customers and company users, because a company user has both roles. The cart tools, the order tool, and `get_company_context` use this. |
| `[AgenticCommerceConfig::ROLE_COMPANY_USER]` | Only company users. Use it for a tool that makes sense only for a company, for example a tool that reads company data. No tool of the feature uses this role. |

</div>

If you pass more than one role, the principal must have all of them. For example, to allow the example tool only for company users, change the first line of `execute()`:

```php
$this->toolAccessGuard->denyAccessUnlessGranted($this->getScope(), [AgenticCommerceConfig::ROLE_COMPANY_USER]);
```

### 2) Register the tool class as a service

The bundle of the feature registers only its own tools. Register your class in `config/GlueStorefront/ApplicationServices.php`. The defaults of this file switch autowiring and autoconfiguration on, so the tag of `ToolInterface` is added for you:

**config/GlueStorefront/ApplicationServices.php**

```php
<?php

use Pyz\Glue\AgenticCommerce\Tool\GetOrderStatusTool;
use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;

return static function (ContainerConfigurator $configurator): void {
    $services = $configurator->services()
        ->defaults()
        ->autowire()
        ->public()
        ->autoconfigure();

    $services->set(GetOrderStatusTool::class);
};
```

If your file already has these defaults, only add the `$services->set()` line.

### 3) Add the operation to the resource

A tool is an operation of the resource `agentic-commerce-tools`. Add your operation in the project layer of the resource schema. The project layer is merged over the schema of the feature, and an operation is identified by its `name`:

**src/Pyz/Glue/AgenticCommerce/resources/api/storefront/agentic-commerce-tools.resource.yml**

```yaml
resource:
    name: AgenticCommerceTool
    shortName: agentic-commerce-tools

    operations:
        - type: Get
          name: getAgenticCommerceOrderStatus
          uriTemplate: '/agentic-commerce/tools/get-order-status'
          security: "is_granted('ROLE_SCOPE_ORDER_READ')"
          extraProperties:
              agenticCommerce: true
          openapi: false
          normalizationContext:
              gen_id: false
          mcp:
              name: get_order_status
              title: 'Get order status'
              description: 'Returns the state of each item of one order of the principal by its order reference. Needs the order:read scope.'
              annotations:
                  readOnlyHint: true
                  idempotentHint: true
                  openWorldHint: false
          openapiContext:
              summary: 'Returns the item states of one order of the principal'
              parameters:
                  - name: 'orderReference'
                    in: 'query'
                    required: true
                    description: 'Reference of the order.'
                    schema:
                        type: string
                    example: 'DE--1'
              responses:
                  401:
                      description: 'Every direct call of this route: the tool is callable only through /mcp, so the firewall accepts no access token here.'
```

Pay attention to the following keys:

<div class="width-100">

| KEY | PURPOSE |
| --- | --- |
| `extraProperties.agenticCommerce: true` | Puts the route under the firewall of the feature. Every operation of a protected resource needs it. |
| `security` | The role of the scope: `ROLE_SCOPE_` followed by the scope in upper case, with `:` replaced by `_` and `-` replaced by `__` (two underscores). For `order:read`, it is `ROLE_SCOPE_ORDER_READ`. For `agentic-commerce:principal-read`, it is `ROLE_SCOPE_AGENTIC__COMMERCE_PRINCIPAL__READ`. |
| `mcp.name` | The tool name. It must be the same as `getName()` of the tool class. |
| `openapiContext.parameters` | The arguments of the tool. Each entry with `in: query` becomes an argument. Use camel case names. |

</div>

For the other keys of the `mcp` section, see [Tool schema keys](/docs/dg/dev/ai/ai-commerce/storefront-mcp-server/add-tools-to-storefront-mcp-server.html#tool-schema-keys).

### 4) Declare the scope of the tool

The MCP server refuses every tool that is not in the tool-to-scope map. The feature fills this map with `CommerceAgenticCommerceMcpToolScopeProviderPlugin`. Add a plugin of your own that implements `AgenticCommerceMcpToolScopeProviderPluginInterface`. The method `getToolScopes()` returns the scope for each tool name. For your tool, return the same scope as `getScope()` of the tool class. Do not return an empty string for a tool that implements `ToolInterface`: `/mcp` then does not check the scope before the call, and if `getScope()` is also empty, `ToolAccessGuard` refuses every call. The feature uses an empty string only for `health-check`, a tool that the MCP server itself ships and that needs no scope:

**src/Pyz/Service/AgenticCommerce/Plugin/AgenticCommerce/ProjectAgenticCommerceMcpToolScopeProviderPlugin.php**

```php
<?php

namespace Pyz\Service\AgenticCommerce\Plugin\AgenticCommerce;

use Spryker\Service\Kernel\AbstractPlugin;
use SprykerFeature\Service\AgenticCommerce\Dependency\Plugin\AgenticCommerceMcpToolScopeProviderPluginInterface;
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConfig;

class ProjectAgenticCommerceMcpToolScopeProviderPlugin extends AbstractPlugin implements AgenticCommerceMcpToolScopeProviderPluginInterface
{
    /**
     * @return array<string, string>
     */
    public function getToolScopes(): array
    {
        return [
            'get_order_status' => AgenticCommerceConfig::SCOPE_ORDER_READ,
        ];
    }
}
```

Add the plugin to the Service dependency provider after the plugin of the feature:

**src/Pyz/Service/AgenticCommerce/AgenticCommerceDependencyProvider.php**

```php
protected function getAgenticCommerceMcpToolScopeProviderPlugins(): array
{
    return [
        new CommerceAgenticCommerceMcpToolScopeProviderPlugin(),
        new ProjectAgenticCommerceMcpToolScopeProviderPlugin(),
    ];
}
```

The name is compared exactly, with its case. If two plugins declare the same tool with different scopes, the feature throws `AgenticCommerceConfigurationException`.

### 5) Generate and verify

1. Generate the resources and clear the cache:

   ```bash
   vendor/bin/glue api:generate storefront
   GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue cache:clear
   ```

2. Connect an MCP client as a buyer, as described in [Use and test the Agentic Commerce feature](/docs/dg/dev/ai/ai-commerce/agentic-commerce/use-and-test-agentic-commerce.html). The buyer must allow the scope of your tool on the consent page.
3. Make sure that `tools/list` shows the new tool, and that a call returns the result in `structuredContent`. The result has the keys `tool`, `status`, `ok`, `data`, and `error`. When `ok` is `false`, the MCP result has `isError: true`.

A token without the scope gets `403` with the error `insufficient_scope`.

## Configure the limits of the tools

The limits of the tools of the feature are methods of the configuration classes, for example the maximum number of entries that `update_cart` accepts. The Glue configuration class is `SprykerFeature\Glue\AgenticCommerce\AgenticCommerceConfig`. The specification of each method describes its limit.

The Glue configuration class is a service of the bundle. To change a value, extend the class in your project, override the method, and register your class for the service of the feature in `config/GlueStorefront/ApplicationServices.php`:

**src/Pyz/Glue/AgenticCommerce/AgenticCommerceConfig.php**

```php
<?php

namespace Pyz\Glue\AgenticCommerce;

use SprykerFeature\Glue\AgenticCommerce\AgenticCommerceConfig as SprykerAgenticCommerceConfig;

class AgenticCommerceConfig extends SprykerAgenticCommerceConfig
{
    public function getUpdateCartMaxItems(): int
    {
        return 20;
    }
}
```

**config/GlueStorefront/ApplicationServices.php**

```php
use SprykerFeature\Glue\AgenticCommerce\AgenticCommerceConfig as SprykerAgenticCommerceConfig;

// ...

$services->set(SprykerAgenticCommerceConfig::class, Pyz\Glue\AgenticCommerce\AgenticCommerceConfig::class);
```

Settings in other layers:

- **Client `AgenticCommerceConfig::getCartWriteLockTtlInSeconds()`:** `update_cart` takes a lock on a cart, so that two writes at the same time do not mix. This method returns the seconds after which a lock ends when the call did not free it. The default is `30`. Override it in `Pyz\Client\AgenticCommerce\AgenticCommerceConfig`.
- **Zed `AgenticCommerceConfig::getCartHandoffLifetimeInSeconds()`:** The time that a hand-off link is valid. For the steps, see [Set up the configuration](/docs/dg/dev/ai/ai-commerce/agentic-commerce/install-agentic-commerce.html#2-set-up-the-configuration).

## Extension points

The feature has plugin interfaces for the parts that projects often change. Zed plugins are wired in `Pyz\Zed\AgenticCommerce\AgenticCommerceDependencyProvider`. Service plugins are wired in `Pyz\Service\AgenticCommerce\AgenticCommerceDependencyProvider`. Each dependency provider extends the one of the feature and overrides the method of the stack.

<div class="width-100">

| INTERFACE | WHAT IT DECIDES | WHERE IT IS WIRED |
| --- | --- | --- |
| `AgenticCommerceScopeProviderPluginInterface` | Which scopes a module declares, and the glossary key of each scope for the consent page. The first declaration of a name wins. | Zed `getAgenticCommerceScopeProviderPlugins()` |
| `AgenticCommercePrincipalResolverPluginInterface` | Which principals a buyer can choose on the consent page, for example the customer or a company user. The first plugin that returns a principal supplies all candidates. | Zed `getAgenticCommercePrincipalResolverPlugins()` |
| `AgenticCommerceScopeFilterPluginInterface` | Which scopes a principal can hold. A plugin can only remove scopes, for example by the permissions of a company role. It runs when the consent page lists scopes, when a consent is created, and on every refresh of a token. | Zed `getAgenticCommerceScopeFilterPlugins()` |
| `AgenticCommerceConsentConstraintPluginInterface` | One limit that the consent page offers to the buyer, for example an order budget. It defines the field, the validation, and the stored type. | Zed `getAgenticCommerceConsentConstraintPlugins()` |
| `AgenticCommerceAuthorizationDetailsAwareConstraintPluginInterface` | Extends the constraint interface. It lets a client ask for a limit in the `authorization_details` parameter (RFC 9396), and makes sure the buyer can only keep or narrow the limit. | Zed `getAgenticCommerceConsentConstraintPlugins()` |
| `AgenticCommerceOrderConstraintCheckerPluginInterface` | Refuses an order when it breaks one stored limit of the consent. | Zed `getAgenticCommerceOrderConstraintCheckerPlugins()` |
| `AgenticCommerceOrderPlacementCheckerPluginInterface` | Decides for one kind of principal whether the authority of this principal covers an order, for example quote approval and order total limit. | Zed `getAgenticCommerceOrderPlacementCheckerPlugins()` |
| `AgenticCommerceConsentEventRetentionPluginInterface` | Which consent events housekeeping must keep, because something outside the feature uses them, for example an order. | Zed `getAgenticCommerceConsentEventRetentionPlugins()` |
| `AgenticCommerceConsentPostRevokePluginInterface` | Reacts after consents are revoked or expired, for example to drop state that a feature keeps for each consent. | Zed `getAgenticCommerceConsentPostRevokePlugins()` |
| `AgenticCommerceTokenPreIssuePluginInterface` | Checks a condition before the shop issues an access token and a refresh token. A plugin throws an exception to stop the issue. | Zed `getAgenticCommerceTokenPreIssuePlugins()` |
| `AgenticCommerceProtectedResourceProviderPluginInterface` | Which sets of Glue Storefront paths only a token of an AI assistant can reach, and which scopes each set accepts. | Service `getAgenticCommerceProtectedResourceProviderPlugins()` |
| `AgenticCommerceMcpToolScopeProviderPluginInterface` | The scope that each MCP tool needs. See [Add an MCP tool](#add-an-mcp-tool). | Service `getAgenticCommerceMcpToolScopeProviderPlugins()` |

</div>

All interfaces are in the `Dependency\Plugin` namespace of the layer. For the exact rules of each method, read the specification in the interface.

The feature ships the following plugins for these interfaces:

<div class="width-100">

| INTERFACE | PLUGINS OF THE FEATURE |
| --- | --- |
| Scope provider | `AgenticCommercePrincipalScopeProviderPlugin`, `AgenticCommerceCatalogScopeProviderPlugin`, `AgenticCommerceCompanyScopeProviderPlugin`, `AgenticCommerceCartScopeProviderPlugin`, `AgenticCommerceOrderScopeProviderPlugin` |
| Principal resolver | `AgenticCommerceCustomerPrincipalResolverPlugin`, `AgenticCommerceCompanyUserPrincipalResolverPlugin` |
| Protected resource provider | `PrincipalAgenticCommerceProtectedResourceProviderPlugin`, `McpAgenticCommerceProtectedResourceProviderPlugin` |
| MCP tool scope provider | `CommerceAgenticCommerceMcpToolScopeProviderPlugin` |

</div>

The feature ships no plugin for the other interfaces. The stacks are empty until you add plugins.

### Write your own plugin

The following example is a scope filter. It removes the scope `cart:write` from every principal that is not a company user:

**src/Pyz/Zed/AgenticCommerce/Communication/Plugin/AgenticCommerce/CartWriteCompanyUserOnlyScopeFilterPlugin.php**

```php
<?php

namespace Pyz\Zed\AgenticCommerce\Communication\Plugin\AgenticCommerce;

use Generated\Shared\Transfer\AgenticCommercePrincipalTransfer;
use Spryker\Zed\Kernel\Communication\AbstractPlugin;
use SprykerFeature\Shared\AgenticCommerce\AgenticCommerceConfig;
use SprykerFeature\Zed\AgenticCommerce\Dependency\Plugin\AgenticCommerceScopeFilterPluginInterface;

class CartWriteCompanyUserOnlyScopeFilterPlugin extends AbstractPlugin implements AgenticCommerceScopeFilterPluginInterface
{
    /**
     * @param list<string> $scopes
     *
     * @return list<string>
     */
    public function filterScopes(AgenticCommercePrincipalTransfer $agenticCommercePrincipalTransfer, array $scopes): array
    {
        if ($agenticCommercePrincipalTransfer->getPrincipalType() === AgenticCommerceConfig::PRINCIPAL_TYPE_COMPANY_USER) {
            return $scopes;
        }

        return array_values(array_filter(
            $scopes,
            static fn (string $scope): bool => $scope !== AgenticCommerceConfig::SCOPE_CART_WRITE,
        ));
    }
}
```

Wire it in the Zed dependency provider:

**src/Pyz/Zed/AgenticCommerce/AgenticCommerceDependencyProvider.php**

```php
/**
 * @return list<\SprykerFeature\Zed\AgenticCommerce\Dependency\Plugin\AgenticCommerceScopeFilterPluginInterface>
 */
protected function getAgenticCommerceScopeFilterPlugins(): array
{
    return [
        new CartWriteCompanyUserOnlyScopeFilterPlugin(),
    ];
}
```

A filter never adds a scope. A scope that is not in the original list is dropped from the result. Because the filter also runs on every refresh of a token, a changed rule applies to the next refreshed token.

### Key separation check

The feature signs its access tokens with its own key pair. A token of an assistant does not work as a Storefront token, and the other way round. If you want to check before every token issue that the keys of the feature differ from your Storefront OAuth keys, implement `AgenticCommerceTokenPreIssuePluginInterface` and throw an exception when the keys are equal. The check is optional: you can reuse the Storefront key pair and the Storefront encryption key. For the trade-off, see [Separate keys](/docs/dg/dev/ai/ai-commerce/agentic-commerce/agentic-commerce.html#separate-keys).

## Order placement checks

{% info_block infoBox "Coming soon" %}

Order placement by an AI assistant is planned for a later release. In version 0.15.1, an assistant cannot place orders, even with the scope `order:place`.

{% endinfo_block %}

When order placement is available, the shop checks every order that an assistant places against the consent of the buyer. The shop refuses the order in the following cases:

- The consent is not active, or it does not belong to the buyer who checks out.
- The consent does not grant the scope `order:place`.
- The order breaks a limit that the buyer set on the consent: an order total limit, a list of allowed merchants, a list of allowed categories, or an order budget for a period.
- The authority of the buyer does not cover the order, for example because the order needs a quote approval.

## Housekeeping

{% info_block infoBox "Coming soon" %}

Automatic housekeeping is planned for a later release. In version 0.15.1, housekeeping does not run, so consents are not moved to `expired` and old data is not deleted.

{% endinfo_block %}

Delegated access creates data that grows over time: consents, consent events, and clients that registered themselves. When housekeeping is available, it keeps this data small with the following steps:

- Expire consents that are past their end date.
- Delete clients that registered themselves and never got a consent, after 7 days.
- Delete consent events that are older than 365 days. The newest event of each consent and every event that an order uses are kept.
- Delete revoked and expired consents 365 days after their last change.
- Clear the IP address and the user agent of consent events after 30 days.

Housekeeping deletes consent events and revoked or expired consents only after you add a plugin of `AgenticCommerceConsentEventRetentionPluginInterface`. The feature ships no such plugin. Without one, housekeeping skips both steps and logs a warning.

## Test your changes

The package publishes its Codeception helpers, so your project tests can use them. The helpers are in the autoload of `spryker-feature/agentic-commerce`, in the namespace `SprykerFeatureTest\<Layer>\AgenticCommerce\Helper`. The helpers of the `StorefrontApi` suite are in the namespace `SprykerFeatureTest\Glue\AgenticCommerce\StorefrontApi\Helper`. Add the helpers that you need to the `modules` list of your `codeception.yml`.

<div class="width-100">

| HELPER | LAYER | USE IT TO |
| --- | --- | --- |
| `AgenticCommerceHelper` | Shared | Create clients, consents, and valid authorization requests. Set the plugin stacks: scope providers, principal resolvers, scope filters, token pre-issue plugins, and protected resource providers. Block a client or mock a Client ID Metadata Document. |
| `AgenticCommerceServiceHelper` | Service | Set the protected resource provider plugins and the MCP tool scope provider plugins. |
| `AgenticCommerceClientTokenHelper` | Client | Sign tokens with the delegated key or the Storefront key, and test the token validator plugin. |
| `AgenticCommerceAuthenticatedConsentHelper` | Client | Reset the authenticated consent of the Client before and after each test, so tests do not share it. |
| `AgenticCommerceConsentUsageCacheHelper` | Client | Test the consent usage cache with a fake clock, in-memory Redis, or failing Redis. |
| `AgenticCommercePrincipalHelper` | Zed | Create customer principals and company user principals, company administrators, and company consents. |
| `AgenticCommerceRequestConsentHelper` | Zed | Put the consent of a delegated call into a Zed request. |
| `AgenticCommerceCascadeActorHelper` | Zed | Set the acting company user or the Back Office user of a Zed request. |
| `AgenticCommerceRevocationTriggerHelper` | Zed | Revoke a consent as the customer, and set the post-revoke plugins. |
| `AgenticCommerceCartHandoffHelper` | Zed | Create carts, consents with `cart:write`, and cart hand-off links, and let a link expire. |
| `AgenticCommerceCheckoutHelper` | Zed | Create quotes, consents, limits, budgets, and attributed orders to test the order placement checks. |
| `AgenticCommerceConsentCacheHelper` | Zed | Fill the consent cache and the rate limit bucket, and test the kill switch. |
| `AgenticCommerceHousekeepingHelper` | Zed | Create consents and consent events of a given age, set the retention plugins, and read the result of housekeeping. |
| `AgenticCommerceContextHelper` | Glue | Create a request with a real delegated access token: a customer, a client, a consent, and a token from the real token path. |
| `AgenticCommerceGlueSecurityHelper` | Glue | Authenticate a delegated identity in the firewall. |
| `AgenticCommerceCheckoutHelper` | Glue | Mock the result of an order placement check. |
| `AgenticCommerceMcpHelper` | Glue, `StorefrontApi` | Call the tools on `/mcp` with the token of the last delegated access context, and read the tool result. |
| `DelegatedAccessFlowHelper` | Glue, `StorefrontApi` | Run the whole flow: consent, authorization code, token request, refresh, and revocation. |
| `DelegatedConsentCacheHelper` | Glue, `StorefrontApi` | Revoke a consent as a customer or a company administrator, and check the consent cache. |
| `AgenticCommerceYvesHelper` | Yves | Create controllers, plugins, and widgets of the Yves pages, and read session values and flash messages. |

</div>

The Glue Storefront API tests are in the folder `StorefrontApi` of the module. They run the tools on `/mcp` with a real delegated access token. Use `AgenticCommerceMcpHelper` as the starting point for the tests of your own tool: call the tool with `callMcpTool()`, and read the result with `grabToolResult()`.
