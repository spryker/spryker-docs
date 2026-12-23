---
title: Upgrade to API Platform 5
description: How to move your project to API Platform 5, which composer packages changed, and which package you need for tests.
last_updated: Dec 18, 2026
template: howto-guide-template
related:
  - title: Integrate API Platform
    link: docs/integrations/spryker-api/migrate-from-glue-to-api-platform/integrate-api-platform.html
  - title: API Platform configuration
    link: docs/integrations/spryker-api/api-platform/configuration.html
  - title: Test API Platform resources
    link: docs/integrations/spryker-api/api-platform/testing.html
  - title: Upgrade API Platform resources to typed nested objects
    link: docs/integrations/spryker-api/migrate-from-glue-to-api-platform/upgrade-to-api-platform-typed-nested-objects.html
---

This document describes how to move a project from API Platform 4 to API Platform 5. The `spryker/api-platform` module supports both major versions, so you can upgrade when it suits your project. The upgrade does not change the JSON that your API clients send or receive.

The following changes are part of the module releases that you need:

- `spryker/api-platform` 1.56.0 allows API Platform 5 and keeps the JSON:API links of API Platform 4.
- `spryker/api-platform` 1.59.0 removes the `api-platform/api-pack`, `api-platform/doctrine-orm`, and `api-platform/doctrine-common` dependencies.
- `spryker/api-platform` 1.60.1 raises the minimum version of the API Platform 5 packages to 5.0.8.

## Prerequisites

- API Platform is integrated as described in [Integrate API Platform](/docs/integrations/spryker-api/migrate-from-glue-to-api-platform/integrate-api-platform.html).
- Your project uses `spryker/api-platform` 1.56.0 or later. Use 1.60.1 or later to get the current minimum versions.
- Your project uses Symfony 7.4. API Platform 5 does not support Symfony 6.4, although `spryker/api-platform` still allows it. On Symfony 6.4, `composer update` can keep API Platform 4 without an error, and the installation of `api-platform/test` in step 3 then fails. To upgrade, see [Upgrade to Symfony 7.4](/docs/dg/dev/upgrade-and-migrate/upgrade-to-symfony-7.html).

## 1. Update the packages

From 1.60.1, `spryker/api-platform` requires version `^4.3.0 || ^5.0.8` of each `api-platform/*` package. A few packages need a later 4.x minimum, for example `api-platform/symfony` `^4.3.17`. The 4.x constraints did not change. Version 5.0.8 includes fixes for JSON:API links that are built from URI templates, and for serializer caches that were kept between requests. Version 5 of API Platform also lets you use version 0.9 of `mcp/sdk`.

If your project requires `api-platform/*` packages directly in its `composer.json`, allow the new versions in these constraints. Then update the module and the packages in one composer run:

```bash
composer update spryker/api-platform "api-platform/*" --with-dependencies
```

Check the installed version:

```bash
composer show api-platform/symfony
```

## 2. Require the packages that API Platform no longer installs

Before 1.59.0, `spryker/api-platform` required `api-platform/api-pack`, which installed many packages. The module no longer requires `api-platform/api-pack`, `api-platform/doctrine-orm`, and `api-platform/doctrine-common`. API Platform does not use its Doctrine integration in Spryker, so these packages are not needed. The change also removes the abandoned `doctrine/cache` and `doctrine/common` packages from your installation.

The module now requires `symfony/framework-bundle`, `symfony/twig-bundle`, and `spryker/symfony` itself, so you do not need to add them.

Check your project for code that relied on the packages from `api-platform/api-pack`:

- If your project uses Doctrine ORM, require it directly.
- If your project uses `nelmio/cors-bundle`, require it directly.
- If a `bundles.php` file of your project registers a bundle of a package that is no longer installed, require that package or remove the entry.

For example:

```bash
composer require nelmio/cors-bundle
```

## 3. Install the package for tests

On API Platform 5, the API test cases that the module ships need the `api-platform/test` package. The module only suggests it. Install it as a development dependency in every project or module that runs API Platform tests:

```bash
composer require --dev api-platform/test
```

API Platform 5 requires this package to use the shipped test cases. For the test setup, see [Test API Platform resources](/docs/integrations/spryker-api/api-platform/testing.html).

## 4. Regenerate API classes and warm the cache

```bash
vendor/bin/glue api:generate
GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue cache:clear
GLUE_APPLICATION=GLUE_STOREFRONT vendor/bin/glue cache:warmup
```

Repeat the cache commands with `GLUE_APPLICATION=GLUE_BACKEND` if you use Backend API resources. In a Docker-based environment, restart the Glue containers afterwards so OPcache picks up the regenerated classes.

## Behavior that stays the same

`spryker/api-platform` adapts API Platform 5 so that existing clients keep working:

- **JSON:API links.** The `self` links and the relationship links of a response stay unchanged. The links of a collection do not contain the `page` parameters in `links.self`, as on API Platform 4.
- **Nested object errors.** An invalid value in a nested value object still returns the type error of the leaf property.

If you find a difference in the JSON:API links after the upgrade, check that all `api-platform/*` packages are at version 5.0.8 or later.
