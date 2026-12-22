---
title: API Platform security
description: Understanding authentication and authorization in API Platform resources.
last_updated: Dec 22, 2026
template: concept-topic-template
related:
  - title: API Platform
    link: docs/integrations/spryker-api/api-platform/api-platform.html
  - title: Integrate API Platform security
    link: docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html
  - title: Resource schemas
    link: docs/integrations/spryker-api/api-platform/resource-schemas.html
  - title: Native API Platform resources
    link: docs/integrations/spryker-api/api-platform/native-api-platform-resources.html
  - title: Symfony Security documentation
    link: https://symfony.com/doc/current/security.html
redirect_from:
  - /docs/dg/dev/architecture/api-platform/security.html
---

This document explains how authentication and authorization work in the API Platform integration and how to secure your API resources.

## Overview

Spryker's API Platform security is built on Symfony's [SecurityBundle](https://symfony.com/doc/current/security.html) and provides the following:

- **Authentication**: Bearer token (JWT) validation using Spryker's OAuth infrastructure.
- **Authorization**: Security expressions on resources and operations using Symfony's `is_granted()` function.
- **Role mapping**: OAuth scopes from JWT tokens are automatically mapped to Symfony roles.

For setup instructions, see [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html).

## How authentication works

When a request includes an `Authorization: Bearer <token>` header, the following flow is executed:

1. The `OauthAuthenticator` extracts the Bearer token from the request header.
2. The token is validated locally using Spryker's OAuth client infrastructure — no Zed call is required.
3. JWT claims (user ID, scopes, client ID) are extracted from the validated token.
4. An `ApiUser` object is created with the extracted claims and made available through Symfony's security system.

If no `Authorization` header is present, the request proceeds as unauthenticated. Resources that require authentication must enforce it using security expressions.

The `OauthAuthenticator` does not run for the endpoints that issue tokens or sign a user in. A stale `Authorization` header on these requests therefore cannot turn a login request into `401`:

- `/token`, `/access-tokens`, and `/refresh-tokens`
- `GET /identity-providers`
- `GET /identity-providers/{identityProvider}`
- `POST /identity-providers/{identityProvider}/authorization-requests`
- `POST /identity-providers/{identityProvider}/access-tokens`

### Resolving the user behind a token

For tokens issued to Back Office and merchant users, the Backend API also resolves the user record behind the token and makes it the acting user of the request. Business rules that depend on the current user then apply as they do in the Back Office and the Merchant Portal. With Persistent ACL enabled for the Backend API, merchant users are scoped to their merchant the way the Merchant Portal does, and Back Office users are not scoped. For the setup, see [Integrate Persistent ACL for merchant API endpoints](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-persistent-acl-for-merchant-api-endpoints.html).

{% info_block warningBox "API Platform only" %}

Resolving the user behind a token is a feature of the API Platform integration and does not exist for the legacy Glue API. Legacy Glue resources run without an acting user: the token data is available as `GlueRequestTransfer.requestUser` only, current-user business rules do not apply, and Persistent ACL cannot scope them.

{% endinfo_block %}

By default, the user is looked up by the `id_user` claim of the token. Only active users qualify: a token of a deactivated or deleted user, or one that resolves to no single user, is rejected with `401` and the error code `003` before the resource is reached.

Tokens issued by a third-party identity provider may not carry `id_user`. To resolve the user from other claims, implement `\Spryker\Shared\UserExtension\Dependency\Plugin\UserIdentityCriteriaExpanderPluginInterface` and register the plugin in `UserDependencyProvider::getUserIdentityCriteriaExpanderPlugins()` of the Glue layer. The plugin receives the decoded claims and maps them onto the user criteria; the default `id_user` lookup applies only when no plugin adds an identifying condition.

```php
<?php

namespace Pyz\Glue\User\Plugin\User;

use Generated\Shared\Transfer\UserCriteriaTransfer;
use Spryker\Shared\UserExtension\Dependency\Plugin\UserIdentityCriteriaExpanderPluginInterface;

class SubjectClaimUserIdentityCriteriaExpanderPlugin implements UserIdentityCriteriaExpanderPluginInterface
{
    public function expand(array $identityClaims, UserCriteriaTransfer $userCriteriaTransfer): UserCriteriaTransfer
    {
        if (!isset($identityClaims['sub'])) {
            return $userCriteriaTransfer;
        }

        $userCriteriaTransfer->getUserConditionsOrFail()->addUsername($identityClaims['sub']);

        return $userCriteriaTransfer;
    }
}
```

### Public by default

The default security configuration grants `PUBLIC_ACCESS` to all paths. This means all endpoints are publicly accessible unless a resource explicitly defines a `security` expression. This approach lets you selectively protect resources rather than maintaining a global allowlist.

A `security` expression protects the routes of the resource that declares it. For the same resource delivered through `?include=`, see [Security of included resources](#security-of-included-resources).

## Security expressions

Security expressions are the primary mechanism for protecting API resources. They use [Symfony's ExpressionLanguage](https://symfony.com/doc/current/security/expressions.html) and are evaluated at different stages of request processing.

{% info_block warningBox "API Platform only" %}

The `security` key of the YAML resource schemas, including expressions like `is_granted('ROLE_MERCHANT_USER') or is_granted('ROLE_BACK_OFFICE_USER')`, is evaluated by the API Platform integration only. Resources of the legacy Glue API have no `security` key; protect them with scopes and route rules instead, as described in [Use Backend API authorization scopes](/docs/integrations/spryker-api/authenticating-and-authorization/backend-api/use-backend-api-authorization-scopes.html) and [Create protected Backend API endpoints](/docs/integrations/spryker-api/authenticating-and-authorization/backend-api/create-protected-backend-api-endpoints.html).

{% endinfo_block %}

### Resource-level security

Apply security to all operations of a resource:

```yaml
resource:
  name: Customers
  shortName: customers
  security: "is_granted('ROLE_USER')"

  operations:
    - type: Get
    - type: Patch
    - type: Delete
```

All operations on this resource require the user to have `ROLE_USER`.

### Operation-level security

Apply security to specific operations while keeping others public:

```yaml
resource:
  name: Customers
  shortName: customers

  operations:
    - type: Post
      # No security — registration is public

    - type: Get
      security: "is_granted('ROLE_USER')"

    - type: Patch
      security: "is_granted('ROLE_USER')"

    - type: Delete
      security: "is_granted('ROLE_USER')"
```

Operation-level security overrides resource-level security for that specific operation.

{% info_block warningBox "Declare security on the resource" %}

Bearer token validation runs only for resources that declare a `security` expression at the resource level. If only the operations carry expressions, an anonymous request skips authentication and is answered with `403` instead of `401`. When the operations of a resource need different roles, declare the union at the resource level and narrow it per operation:

```yaml
resource:
  name: Reports
  shortName: reports
  security: "is_granted('ROLE_MERCHANT_USER') or is_granted('ROLE_BACK_OFFICE_USER')"

  operations:
    - type: Get
      security: "is_granted('ROLE_MERCHANT_USER') or is_granted('ROLE_BACK_OFFICE_USER')"
    - type: Delete
      security: "is_granted('ROLE_BACK_OFFICE_USER')"
```

When each audience gets its own routes, prefer one resource per audience with a single resource-level role instead of narrowing per operation. The merchant profile resources follow this pattern: `merchant-profile` (`/merchant-profile`) declares `is_granted('ROLE_MERCHANT_USER')`, and `merchant-profiles` (`/merchant-profiles/{merchantReference}`) declares `is_granted('ROLE_BACK_OFFICE_USER')`; each resource then also has its own JSON:API type.

{% endinfo_block %}

### Security of included resources

A `security` expression protects the routes of its resource. A client can also receive the resource through `?include=` on another resource. How the resource is protected there depends on how the parent resource declares the include:

| Include declared with | Who checks access |
|-----------------------|-------------------|
| `uriVariableMappings` | The framework. Before it loads the related resources, it evaluates the `security` expression of the read operation the include points to. |
| `resolverClass` | The resolver class. The framework does not evaluate the `security` expression of the target resource. |

For an include declared with `uriVariableMappings`:

- When access is denied, the relationship is left out of the response. The request for the parent resource still succeeds, and no error is returned for the include.
- The expression is evaluated as if the client requested the included resource directly. Voters and expressions that read the current request get the operation and the URI variables of the included resource, not of the parent.
- The URI variables of the include are available as expression variables. The `object` variable is `null`, because the check runs before the resources are loaded.
- The operation is selected by the `uriTemplate` of the include. Without a matching `uriTemplate`, the framework takes the read operations that have the same URI variables as the include. If none match, every read operation of the target resource must grant access.

The check is done by `Spryker\ApiPlatform\Relationship\RelationshipAccessChecker`, which implements `RelationshipAccessCheckerInterface::isGranted()`. The relationship configuration that API Platform compiles for each include holds the target resource class and the `uriTemplate` of the include for it.

{% info_block warningBox "When an include is not checked" %}

The framework returns the related resources without an access check in these cases:

- Neither the selected read operation nor its resource declares a `security` expression.
- The target resource has no `Get` or `GetCollection` operation.
- The Symfony `SecurityBundle` is not registered in the `config/<Application>/bundles.php` file of the application. If a `.resource.yml` file declares a security expression, the container build fails instead. For the setup, see [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html).

Declare a `security` expression on every resource that needs protection, also when clients reach it only through `?include=`.

{% endinfo_block %}

{% info_block warningBox "Custom resolvers own their authorization" %}

A relationship resolver set with `resolverClass` returns resources directly, so the `security` expression of the target resource is not applied to them. The resolver must return only the data that the current user is allowed to read. For example, a resolver that loads wishlists by the customer reference of the parent returns them only when the parent is the authenticated customer. See [Custom relationship resolvers](/docs/integrations/spryker-api/api-platform/relationships.html#custom-relationship-resolvers).

{% endinfo_block %}

### Post-denormalize security

Evaluated after the request body has been deserialized into the resource object. This lets you check authorization based on the submitted data:

```yaml
resource:
  name: Orders
  shortName: orders
  securityPostDenormalize: "is_granted('EDIT', object)"
```

The `object` variable refers to the deserialized resource instance.

### Post-validation security

Evaluated after validation has passed. Use this when authorization depends on validated data:

```yaml
resource:
  name: Payments
  shortName: payments
  securityPostValidation: "is_granted('PROCESS', object)"
```

### Expression variables

The following variables are available in security expressions:

| Variable | Description |
|----------|-------------|
| `user` | The authenticated `ApiUser` object, or `null` if unauthenticated |
| `object` | The resource object (available in `securityPostDenormalize` and `securityPostValidation`) |
| `request` | The current Symfony `Request` object |

### Common expression patterns

```yaml
# Require any authenticated user
security: "is_granted('ROLE_USER')"

# Require a specific role
security: "is_granted('ROLE_ADMIN')"

# Allow authenticated users OR public access
security: "is_granted('PUBLIC_ACCESS') or is_granted('ROLE_USER')"
```

### Spryker-specific security keys

In addition to the standard `security`, `securityPostDenormalize`, and `securityPostValidation` expressions, resource schemas support the following Spryker-specific keys that control how denials are reported:

| Key | Purpose |
|-----|---------|
| `securityMessage` | Custom message returned when the `security` expression denies access. |
| `securityCode` | Glue-compatible numeric error code returned with `403 Forbidden` when an authenticated user is denied. |
| `securityGetStatusCode` | For GET requests, the status code to return instead of `403`—typically `404`. The response is rewritten to the provider's not-found error so the API does not reveal whether the resource exists. |
| `securityBearerAuthRequired` | Marks the resource as requiring Bearer authentication. Unauthenticated requests receive the standard `403` `Missing access token.` response. |
| `securityAnonymousAuthRequired` | Appends `or request.headers.has('X-Anonymous-Customer-Unique-Id')` to the security expression at generation time, letting guest customers through. |
| `securityPostDenormalizeMessage`, `securityPostValidationMessage` | Custom messages for the corresponding expressions. |

Example from the Customers resource:

```yaml
resource:
  name: Customers
  shortName: customers
  security: "is_granted('ROLE_CUSTOMER')"
  securityCode: '411'
  securityGetStatusCode: 404
  securityBearerAuthRequired: true
```

### Permission check for each operation

You can make a security voter decide on each operation separately. With the `operation_permission_check` option, API Platform adds an `is_granted()` check of a permission identifier, such as `api.storefront.orders.get-collection`, to the security expression of every operation. For the setup and the `api:permission-registry:dump` command, see [Check permissions for each operation](/docs/integrations/spryker-api/api-platform/configuration.html#check-permissions-for-each-operation).

## Roles and OAuth scope mapping

When a JWT token is validated, OAuth scopes are automatically mapped to Symfony roles using the following convention:

| OAuth Scope | Symfony Role |
|-------------|-------------|
| `read` | `ROLE_READ` |
| `write` | `ROLE_WRITE` |
| `admin` | `ROLE_ADMIN` |
| `customer` | `ROLE_CUSTOMER` |
| `back-office-user` | `ROLE_BACK_OFFICE_USER` |
| `merchant-user` | `ROLE_MERCHANT_USER` |
| `{custom_scope}` | `ROLE_{CUSTOM_SCOPE}` |

The scope name is uppercased and hyphens become underscores, so the roles match the ones the Back Office and the Merchant Portal use. The `user` scope, which every Back Office and merchant user token carries, is not mapped to a role; instead, every authenticated caller holds `ROLE_USER`. Use `ROLE_BACK_OFFICE_USER` or `ROLE_MERCHANT_USER` to distinguish the two audiences. For how the tokens are obtained, see [Authenticate as a Back Office user](/docs/pbc/all/identity-access-management/latest/manage-using-glue-api/glue-api-authenticate-as-a-back-office-user.html) and [Authenticate as a merchant user](/docs/pbc/all/identity-access-management/latest/manage-using-glue-api/glue-api-authenticate-as-a-merchant-user.html).

All authenticated users automatically receive `ROLE_USER` in addition to their scope-based roles.

The mapping rule is: the scope name is uppercased and prefixed with `ROLE_`.

## Accessing the authenticated user

In providers and processors, you can access the authenticated user through Symfony's `Security` service.

### In a provider

```php
use Spryker\ApiPlatform\State\Provider\AbstractStorefrontProvider;
use Symfony\Bundle\SecurityBundle\Security;

class CustomersStorefrontProvider extends AbstractStorefrontProvider
{
    public function __construct(
        protected Security $security,
    ) {
    }

    protected function provideItem(): ?object
    {
        $user = $this->security->getUser();

        if ($user === null) {
            return null;
        }

        // $user is an instance of ApiUser
        $userId = $user->getUserIdentifier();

        // Access OAuth metadata
        $oauthClientId = $user->getOauthClientId();

        // Fetch and return the customer data using the user ID
    }
}
```

### In a processor

```php
use Spryker\ApiPlatform\State\Processor\AbstractStorefrontProcessor;
use Symfony\Bundle\SecurityBundle\Security;

class CustomersStorefrontProcessor extends AbstractStorefrontProcessor
{
    public function __construct(
        protected Security $security,
    ) {
    }

    protected function processPatch(mixed $data): mixed
    {
        $user = $this->security->getUser();

        // Use the authenticated user context for business logic
    }
}
```

### ApiUser properties

The `ApiUser` object provides the following methods:

<div class="width-100">

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getUserIdentifier()` | `string` | The user ID extracted from the JWT token |
| `getRoles()` | `array` | All roles including `ROLE_USER` and scope-mapped roles |
| `getOauthClientId()` | `string` | The OAuth client ID from the token |
| `getOauthAccessTokenId()` | `string` | The OAuth access token ID |
| `getUserData()` | `array` | The user data from the JSON in the `sub` claim of the token, or an empty array if `sub` does not contain JSON |

</div>

## Error responses

Error responses keep the Glue-compatible JSON:API format. The exact response depends on why access was denied:

- **Missing token on a protected resource**: the `GlueAuthenticationEntryPoint` returns `403 Forbidden` with the standard Glue error:

  ```json
  {
      "errors": [
          {
              "code": "002",
              "status": 403,
              "detail": "Missing access token."
          }
      ]
  }
  ```

- **Authenticated user denied by a security expression**: the API returns `403 Forbidden` with the resource's configured `securityCode` and `securityMessage`.

- **GET requests on resources with `securityGetStatusCode`**: instead of `403`, the response is rewritten to the configured status—typically `404` with the provider's not-found error—so the API does not reveal whether a resource exists for someone else's account.

- **Resources that do not require Bearer tokens** (`securityBearerAuthRequired` not set, for example agent endpoints): an unauthenticated denial returns `401` with the resource's configured error code.

- **Authenticated user refused by a project voter for restricted content**: Customer Access itself refuses only callers without a token. To refuse authenticated callers too, enable the [permission check for each operation](#permission-check-for-each-operation) and register a voter in your project. When the voter refuses an operation whose resource belongs to a restricted Customer Access content type, it must set the request attribute `_customer_access_denied` to `true`. `CustomerAccessRestApiConfig::getCustomerAccessContentTypeToResourceTypeMapping()` defines which resources belong to a content type. The API then returns `403 Forbidden` with the error code `803` and the detail `Access to this content is restricted.`:

  ```json
  {
      "errors": [
          {
              "code": "803",
              "status": 403,
              "detail": "Access to this content is restricted."
          }
      ]
  }
  ```

### Shared error codes

Some error codes can occur on every operation of an API, so you do not declare them on each operation. `ApiPlatformConfig::getSharedErrorCodes()` returns them for each status. The Storefront API returns `403` with code `803`. The Backend API has no shared error codes.

API Platform adds the shared codes to the OpenAPI examples of every response that declares `codes` of its own, and the contract coverage check does not demand a test for them. For declaring `codes` in a resource schema, see [Declaring responses and error codes](/docs/integrations/spryker-api/api-platform/resource-schemas.html#declaring-responses-and-error-codes).
