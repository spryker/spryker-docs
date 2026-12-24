---
title: API Platform configuration
description: Configure API Platform in Spryker using PHP-based configuration files with environment-specific settings.
last_updated: Dec 22, 2026
template: howto-guide-template
related:
  - title: Security
    link: docs/integrations/spryker-api/authenticating-and-authorization/security.html
redirect_from:
  - /docs/dg/dev/architecture/api-platform/configuration.html
---

This page is the canonical reference for all API Platform configuration in Spryker. API Platform is configured through **two** PHP config files per application: the native `api_platform.php` (API Platform's own options, with Spryker adaptations for PHP-based configuration and environment control) and Spryker's `spryker_api_platform.php` (which drives schema generation). Both are documented below.

## Configuration file locations

Each application layer carries two configuration files:

| Application | Native API Platform config | Spryker generator config |
|---|---|---|
| Glue | `config/Glue/packages/api_platform.php` | `config/Glue/packages/spryker_api_platform.php` |
| GlueStorefront | `config/GlueStorefront/packages/api_platform.php` | `config/GlueStorefront/packages/spryker_api_platform.php` |
| GlueBackend | `config/GlueBackend/packages/api_platform.php` | `config/GlueBackend/packages/spryker_api_platform.php` |

- **`api_platform.php`** configures API Platform itself (Swagger, formats, pagination defaults, resource mapping paths). Documented under [Native API Platform configuration](#native-api-platform-configuration-apiplatformphp) below.
- **`spryker_api_platform.php`** configures Spryker's schema generator (which API types an application serves, where schemas are scanned, which modules stay on Glue). Documented under [Resource generation configuration](#resource-generation-configuration-sprykerapiplatformphp) below.

## Released configuration reference

The simplest starting point is a real, released configuration. The links below point to the B2B Demo Marketplace at release `release-202604.0`; check newer releases for updates.

| Application | `api_platform.php` | `spryker_api_platform.php` |
|---|---|---|
| Glue | [api_platform.php](https://github.com/spryker-shop/b2b-demo-marketplace/blob/release-202604.0/config/Glue/packages/api_platform.php) | [spryker_api_platform.php](https://github.com/spryker-shop/b2b-demo-marketplace/blob/release-202604.0/config/Glue/packages/spryker_api_platform.php) |
| GlueStorefront | [api_platform.php](https://github.com/spryker-shop/b2b-demo-marketplace/blob/release-202604.0/config/GlueStorefront/packages/api_platform.php) | [spryker_api_platform.php](https://github.com/spryker-shop/b2b-demo-marketplace/blob/release-202604.0/config/GlueStorefront/packages/spryker_api_platform.php) |
| GlueBackend | [api_platform.php](https://github.com/spryker-shop/b2b-demo-marketplace/blob/release-202604.0/config/GlueBackend/packages/api_platform.php) | [spryker_api_platform.php](https://github.com/spryker-shop/b2b-demo-marketplace/blob/release-202604.0/config/GlueBackend/packages/spryker_api_platform.php) |

## Resource generation configuration (spryker_api_platform.php)

`spryker_api_platform.php` controls Spryker's API Platform schema generator — it is separate from the native `api_platform.php`. Create one in each application layer where you enable API Platform. The files share the same shape; they differ only in `apiTypes()` and in the modules each application still serves via Glue.

Three settings:

- `apiTypes()` — the API types this application serves: `['storefront']` for the Glue and GlueStorefront applications, `['backend']` for the GlueBackend application.
- `sourceDirectories()` — where the generator scans for API Platform schemas. Optional; defaults to `src/Spryker`, `src/SprykerFeature`, and `src/Pyz`. Set it only if your schemas live somewhere else.
- `excludedPathFragments()` — schema paths the generator skips. Use it to keep a module's API Platform schemas hidden from the generator (for example, a module the project still serves via Glue). Each entry is matched as a substring of the full schema path.

{% info_block warningBox "excludedPathFragments does not switch routing" %}

`excludedPathFragments` controls only what the schema generator emits. It does **not** flip routing. A module stays on Glue as long as its `*ResourceRoutePlugin` is registered in the project dependency provider. See [Step 3 — Batch migration in the migration overview](/docs/integrations/spryker-api/migrate-from-glue-to-api-platform/migrate-to-api-platform-overview.html#step-3--batch-migration-default).

{% endinfo_block %}

`config/Glue/packages/spryker_api_platform.php` (storefront example):

```php
<?php

declare(strict_types = 1);

use Symfony\Config\SprykerApiPlatformConfig;

return static function (SprykerApiPlatformConfig $sprykerApiPlatform): void {
    $sprykerApiPlatform->apiTypes(['storefront']);

    // Keep these modules on the Glue REST stack by hiding their API Platform schemas from the generator.
    $sprykerApiPlatform->excludedPathFragments([
        'vendor/spryker/customer/src/Spryker/Customer/resources/api/',
        'vendor/spryker/store/src/Spryker/Store/resources/api/',
        'vendor/spryker/authentication/src/Spryker/Authentication/resources/api/',
    ]);
};
```

For the GlueBackend application, set `apiTypes(['backend'])` and list the modules that application still serves via Glue in `excludedPathFragments()`.

## Additional options of spryker_api_platform.php

Besides the settings above, `spryker_api_platform.php` accepts the options in the following table. In the PHP configuration, call the camel-case method of an option, for example `isMethodNotAllowedStatusEnabled()` for `is_method_not_allowed_status_enabled`.

<div class="width-100">

| OPTION | DEFAULT | DESCRIPTION |
|--------|---------|-------------|
| `is_method_not_allowed_status_enabled` | `true` | Answers a request to an existing path with an unsupported HTTP method with `405` and an `Allow` header. Set it to `false` to answer `404`, as the Glue REST API did. |
| `operation_permission_check` | `false` | Adds a permission check for each operation to its security expression. See [Check permissions for each operation](#check-permissions-for-each-operation). |
| `contract_coverage_excluded_resources` | `[]` | Resource short names that the contract coverage check does not enforce. |
| `contract_coverage_enforced_dimensions` | `[]` | Contract coverage dimensions that fail the check. |
| `contract_coverage_baseline` | `[]` | Coverage items that stay uncovered because of a known bug, each with a reason. See [Temporarily accept known gaps](/docs/integrations/spryker-api/api-platform/contract-coverage.html#temporarily-accept-known-gaps). |
| `contract_coverage_ownership_security_attributes` | `[]` | Security voter attributes that grant access by ownership. |
| `contract_coverage_excluded_unconstrained_attributes` | `[]` | Typed writable attributes that need no constraint. |

</div>

For the contract coverage options, see [Prove API Platform contract coverage](/docs/integrations/spryker-api/api-platform/contract-coverage.html).

Example:

```php
<?php

declare(strict_types = 1);

use Symfony\Config\SprykerApiPlatformConfig;

return static function (SprykerApiPlatformConfig $sprykerApiPlatform): void {
    $sprykerApiPlatform->apiTypes(['storefront']);

    // Answer an unsupported HTTP method on an existing path with 404 instead of 405.
    $sprykerApiPlatform->isMethodNotAllowedStatusEnabled(false);

    $sprykerApiPlatform->operationPermissionCheck(true);
};
```

### Check permissions for each operation

By default, the `security` expression of an operation decides who can call it. With `operation_permission_check` enabled, API Platform gives each operation a permission identifier and joins an `is_granted()` check of this identifier to the security expression of the operation with `and`. A security voter then decides, for each operation, if the caller has the permission.

For example, `GET /orders` with the expression `is_granted('ROLE_CUSTOMER')` becomes `(is_granted('ROLE_CUSTOMER')) and is_granted('api.storefront.orders.get-collection')`. An operation without a `security` expression gets only the permission check.

The identifier has the form `api.<API type>.<resource>.<operation kind>`, for example `api.storefront.orders.get-collection`. The operation kind is one of `get-collection`, `get`, `post`, `put`, `patch`, and `delete`. For an operation on a URI template other than the default `/<resource>` and `/<resource>/{id}`, API Platform appends the name or the URI template of the operation. Operations with the same method and URI template are one endpoint and share the identifier.

{% info_block warningBox "Register a voter before you enable the option" %}

API Platform does not ship a voter for the permission identifiers. If no voter supports them, Symfony denies every request, including requests to operations that were public before, such as login. Register a voter first, then enable `operation_permission_check`.

{% endinfo_block %}

The following example voter maps each identifier to the role that it requires. An identifier that is not in the list is denied. API Platform registers voters in the `Api/<ApiType>/Security` directory of a Glue module automatically:

`src/Pyz/Glue/OrdersRestApi/Api/Storefront/Security/OperationPermissionVoter.php`

```php
<?php

namespace Pyz\Glue\OrdersRestApi\Api\Storefront\Security;

use Symfony\Component\Security\Core\Authentication\Token\TokenInterface;
use Symfony\Component\Security\Core\Authorization\Voter\Vote;
use Symfony\Component\Security\Core\Authorization\Voter\Voter;

class OperationPermissionVoter extends Voter
{
    protected const string PERMISSION_PREFIX = 'api.storefront.';

    protected const string PUBLIC_ACCESS = 'PUBLIC_ACCESS';

    protected const array REQUIRED_ROLES = [
        'api.storefront.access-tokens.post' => self::PUBLIC_ACCESS,
        'api.storefront.orders.get-collection' => 'ROLE_CUSTOMER',
    ];

    protected function supports(string $attribute, mixed $subject): bool
    {
        return str_starts_with($attribute, static::PERMISSION_PREFIX);
    }

    protected function voteOnAttribute(string $attribute, mixed $subject, TokenInterface $token, ?Vote $vote = null): bool
    {
        $requiredRole = static::REQUIRED_ROLES[$attribute] ?? null;

        return $requiredRole === static::PUBLIC_ACCESS || in_array($requiredRole, $token->getRoleNames(), true);
    }
}
```

For more about voters, see [How to use voters to check user permissions](https://symfony.com/doc/current/security/voters.html).

To list the identifiers, run the `api:permission-registry:dump` command. It writes every operation with its identifier, method, URI template, and original security expression to a JSON file. The command exists only when `operation_permission_check` is enabled:

```bash
docker/sdk cli GLUE_APPLICATION=GLUE_STOREFRONT glue api:permission-registry:dump
```

By default, the command writes `PermissionRegistry/<ApiType>.json` in the generated directory, which is `src/Generated/Api` by default. Use `--output` to write another file. The command fails when one identifier belongs to different endpoints.

An operation can name the URI variable that holds the owner of the resource in the `securityOwnership` entry of its `extraProperties`. The registry lists this variable as `ownership_owner_uri_variable`:

```yaml
operations:
  - type: Get
    extraProperties:
      securityOwnership:
        ownerUriVariable: customerReference
```

## Request locale

API Platform sets the locale of a request from the `Accept-Language` header, so validation messages and error responses are in the language of the caller. If the header is missing or no locale matches, a default locale applies.

- **Storefront API:** the locale is chosen from the locales of the current store.
- **Backend API:** a request has no store context, so the locale is chosen from the supported locales of the system configuration. If none matches, the default is the supported English locale, for example `en_US`, or the first supported locale when no English locale is supported. In a provider or processor, `hasLocale()`, `getLocale()`, and `findLocaleName()` of `LocaleAwareTrait` return the resolved locale.

For translating the messages that a module declares, see [Translate validation messages](/docs/integrations/spryker-api/api-platform/validation-schemas.html#translate-validation-messages).

## Native API Platform configuration (api_platform.php)

`api_platform.php` configures API Platform itself. Spryker ships working defaults, so most projects only adjust a few options. The sections below cover the Spryker-specific adaptations and the settings you are most likely to change.

### Spryker-specific differences

#### PHP configuration instead of YAML

Spryker uses PHP configuration with Symfony's type-safe configuration objects instead of YAML files:

```php
use Symfony\Config\ApiPlatformConfig;

return static function (ApiPlatformConfig $apiPlatform, string $env): void {
    // Configuration here
};
```

#### Environment variable for conditional settings

The configuration function receives an `$env` parameter for environment-specific behavior.

Common environment values: `prod`, `dev`, `dockerdev`, `test`

For a full example, see [Enable the documentation UI only in development](#enable-the-documentation-ui-only-in-development).

### Configuration examples

#### Enable the documentation UI only in development

By default, Spryker shows the documentation UI (Swagger UI) only in development environments. You can configure this behavior based on the `$env` parameter:

```php
return static function (ApiPlatformConfig $apiPlatform, string $env): void {
    // Enable developer tools only in development
    if ($env === 'dockerdev') {
        $apiPlatform->enableSwagger(true);
        $apiPlatform->enableSwaggerUi(true);
        $apiPlatform->enableReDoc(true);
        $apiPlatform->enableDocs(true);
    }
};
```

#### Enable debug mode for the Glue kernels

The Symfony kernel of each Glue application takes its debug flag from the application's own configuration constant, not from `APPLICATION_ENV`. The Docker dev configuration wires all three to the `SPRYKER_DEBUG_ENABLED` environment variable:

```php
// config/Shared/config_default-docker.dev.php
$config[GlueApplicationConstants::ENABLE_APPLICATION_DEBUG]
    = $config[GlueBackendApiApplicationConstants::ENABLE_APPLICATION_DEBUG]
    = $config[GlueStorefrontApiApplicationConstants::ENABLE_APPLICATION_DEBUG]
    = (bool)getenv('SPRYKER_DEBUG_ENABLED');
```

With debug enabled, the Symfony container is rebuilt when a resource, provider, or configuration file changes, the API Platform error renderer includes the exception message and trace in error responses, and `spryker_api_platform.debug` follows `%kernel.debug%`. With debug disabled, uncaught exceptions are reduced to a generic `500` and are only visible in the container log.

#### Disable Doctrine integration

Spryker does not use Doctrine with API Platform:

```php
$apiPlatform->doctrine()->enabled(false);
$apiPlatform->doctrineMongodbOdm()->enabled(false);
```

#### Configure resource mapping paths

Specify where API Platform discovers resource classes. By default, only the generated resource directory is configured:

```php
$apiPlatform->mapping()->paths([
    '%kernel.project_dir%/src/Generated/Api/Backend'
]);
```

#### Add custom resource paths

To use native API Platform resources alongside generated resources, add your directories to the mapping paths:

```php
$apiPlatform->mapping()->paths([
    '%kernel.project_dir%/src/Generated/Api/Backend',
    '%kernel.project_dir%/src/Pyz/Glue/*/Api/Backend/Resource',
]);
```

API Platform scans all configured paths for PHP classes with `#[ApiResource]` attributes. Generated and manually created resources coexist without conflict.

{% info_block warningBox "Keep the generated path" %}

Always keep the `src/Generated/Api/{ApiType}` path in the list. Removing it disables all YAML-generated resources.

{% endinfo_block %}

For a complete guide on creating native resources, see [Native API Platform resources](/docs/integrations/spryker-api/api-platform/native-api-platform-resources.html).

#### Set pagination defaults

```php
$apiPlatform->defaults()->paginationItemsPerPage(10);

$apiPlatform->collection()
    ->pagination()
        ->pageParameterName('page')
        ->itemsPerPageParameterName('itemsPerPage');
```

These global defaults apply to all resources. Individual resources can override pagination behavior using per-resource options such as `paginationEnabled`, `paginationItemsPerPage`, `paginationMaximumItemsPerPage`, `paginationClientEnabled`, and `paginationClientItemsPerPage` in their YAML schema files. See [Resource schemas — Pagination](/docs/integrations/spryker-api/api-platform/resource-schemas.html#pagination) for details.

#### Configure supported formats

```php
$apiPlatform->formats('jsonapi', ['mime_types' => ['application/vnd.api+json']]);
$apiPlatform->formats('jsonld', ['mime_types' => ['application/ld+json']]);
$apiPlatform->formats('xml', ['mime_types' => ['application/xml']]);
```

#### Configure security

Security is configured in a separate `security.php` file. For details, see [Integrate API Platform security](/docs/integrations/spryker-api/authenticating-and-authorization/integrate-api-platform-security.html).

## Complete configuration reference

For all available configuration options and their details, refer to the [API Platform Symfony Configuration documentation](https://api-platform.com/docs/core/configuration/#symfony-configuration).

The PHP method names in `ApiPlatformConfig` correspond directly to the YAML keys in the official documentation.
