---
title: Enable Dynamic Multistore
description: Learn how to enable the Dynamic Store feature on the latest codebase
last_updated: Dec 14, 2026
template: howto-guide-template
---


This document describes how to enable [Dynamic Multistore](/docs/pbc/all/dynamic-multistore/latest/base-shop/dynamic-multistore-feature-overview.html) (DMS).

## Prerequisites

If your project version is below 202307.0, [Install Dynamic Multistore](/docs/pbc/all/dynamic-multistore/latest/base-shop/install-and-upgrade/install-features/install-dynamic-multistore.html).

## Enable Dynamic Multistore

{% info_block warningBox "Staging environment" %}

To avoid unexpected downtime and data loss, perform and test *all* of the following steps in a staging environment first.

{% endinfo_block %}

1. Replace `StoreClient::getCurrentStore()` and `StoreFacade::getCurrentStore()` methods with `StoreStorageClient::getStoreNames()`, `StoreStorageClient::findStoreByName()`, or `StoreFacade::getStoreCollection()` in the following:
    - Back Office
    - Merchant Portal
    - Console Commands
    - Gateway
    - BackendAPI

2. Update custom console commands to meet the following rules:
    - `Store(Facade|Client)::getCurrentStore()` isn't used in the code a console command executes.
    - All store-aware commands implement `Spryker\Zed\Kernel\Communication\Console\StoreAwareConsole` and execute actions for a specific store if a store parameter is provided; if not provided, actions are executed for all the stores in the region.
    - Optional: We recommend using the `--store` parameter instead of `APPLICATION_STORE` env variable; both methods are supported.

3. Set up redirects for the changed Storefront URLs. DMS changes the URLs in two ways:
    - The basic domain structure changes from store to region for all the applications. For example, `https://yves.de.mysprykershop.com` changes to `https://yves.eu.mysprykershop.com`. If your domain does not change, for example `https://yves.mysprykershop.com`, this change does not apply to you.
    - If store routing is enabled, the Storefront URLs get a store prefix. For example, `https://yves.eu.mysprykershop.com/` redirects to `https://yves.eu.mysprykershop.com/DE/en`. This change applies even when your domain does not change. Store routing is controlled by the `IS_STORE_ROUTING_ENABLED` configuration constants. In the Spryker demo shops, they follow `SPRYKER_DYNAMIC_STORE_MODE`.

    To prevent negative SEO effects, set up redirects from the old URLs to the new URLs.

4. Update the deploy files used on the environment to DMS mode using the example:

    Original environment variables section:

    ```yaml
    SPRYKER_HOOK_BEFORE_DEPLOY: 'vendor/bin/install -r pre-deploy.dynamic-store-off -vvv'
    SPRYKER_HOOK_AFTER_DEPLOY: 'true'
    SPRYKER_HOOK_INSTALL: 'vendor/bin/install -r production.dynamic-store-off --no-ansi -vvv'
    SPRYKER_HOOK_DESTRUCTIVE_INSTALL: 'vendor/bin/install -r destructive.dynamic-store-off --no-ansi -vvv'
    SPRYKER_YVES_HOST_DE: de.{{DOMAIN_ZONE}}
    SPRYKER_YVES_HOST_AT: at.{{DOMAIN_ZONE}}
    ```

    Updated environment variables section:

    ```yaml
    SPRYKER_HOOK_BEFORE_DEPLOY: 'vendor/bin/install -r pre-deploy -vvv'
    SPRYKER_HOOK_AFTER_DEPLOY: 'true'
    SPRYKER_HOOK_INSTALL: 'vendor/bin/install -r dynamic-store --no-ansi -vvv'
    SPRYKER_HOOK_DESTRUCTIVE_INSTALL: 'vendor/bin/install -r destructive --no-ansi -vvv'
    SPRYKER_DYNAMIC_STORE_MODE: true
    SPRYKER_YVES_HOST_EU: yves.eu.{{DOMAIN_ZONE}}
    ```

    Original regions section:

    ```yaml
    regions:
      EU:
        stores:
          DE:
            services:
              broker:
                namespace: de_queue
              key_value_store:
                namespace: 1
              search:
                namespace: de_search
              session:
                namespace: 2
          AT:
            services:
              broker:
                namespace: at_queue
              key_value_store:
                namespace: 3
              search:
                namespace: at_search
              session:
                namespace: 4
    ```

    Updated regions section:

    ```yaml
    regions:
      EU:
        services:
          broker:
            namespace: eu-docker
          key_value_store:
            namespace: 1
          search:
            namespace: eu_search
    ```

    The key-value store and search namespaces select where the storage and search data is kept. If a namespace changes, for example from `de_search` to `eu_search`, the new key-value database or the new search indexes are empty after the deploy. In this case, synchronize the storage and search data again. If your shop has a single store, you can keep its existing namespaces for the region, and the data stays available.

    In the `groups` section, change every endpoint of every application from `store: <STORE>` to `region: <REGION>`. The following example shows the Yves endpoints.

    Original endpoints:

    ```yaml
    groups:
      EU:
        region: EU
        applications:
          yves_eu:
            application: yves
            endpoints:
              de.{{DOMAIN_ZONE}}:
                store: DE
              at.{{DOMAIN_ZONE}}:
                store: AT
    ```

    Updated endpoints:

    ```yaml
    groups:
      EU:
        region: EU
        applications:
          yves_eu:
            application: yves
            endpoints:
              yves.eu.{{DOMAIN_ZONE}}:
                region: EU
    ```

    If the deploy file has a `docker.testing` section, change `store: <STORE>` to `region: <REGION>` in it too:

    ```yaml
    docker:
      testing:
        region: EU
    ```

5. **Before the first deployment**, create a support case for the environment and provide the `deploy.ABC.yml` file that contains the Dynamic Multistore setup. In the case, specify the RabbitMQ vhost the region uses, especially if you keep an existing vhost as described in the next step. For example: "We have added the Dynamic Multistore setup for environment ABC to our `deploy.ABC.yml` and would like it to be activated. The EU region keeps the existing vhost `de_queue`."

6. Prepare RabbitMQ for the migration. DMS changes the structure of RabbitMQ messages, so migrate only when the queues are empty: wait for all the remaining messages in the queues to be processed. When the queues are empty, enable the maintenance mode.

    The downtime associated with the maintenance mode is limited to the deployment time, which usually takes up to an hour.

    Choose the RabbitMQ virtual host (vhost) for the region. The choice depends on how many vhosts your shop uses with DMS disabled:

    - If your shop uses one vhost for a single store, you can keep this vhost for the region. In the `regions` section of the deploy file, set the broker namespace of the region to the existing vhost:

        ```yaml
        regions:
          EU:
            services:
              broker:
                namespace: de_queue
        ```

        The queue names are the same with DMS enabled and disabled, so the region uses the existing queues. You do not have to create a new vhost or delete the old one.

    - In all other cases, we recommend creating a region-based vhost, for example `eu-docker`, as shown in step 4. The old store vhosts, for example `de_queue` and `at_queue`, are not removed automatically. After the migration, make sure they are empty and delete them.

7. Run a normal deploy for your server pipeline.

8. In a local Docker SDK environment, set up the RabbitMQ queues for the region:

    ```bash
    vendor/bin/console queue:setup
    ```

    In a cloud environment, the `dynamic-store` and `production` install recipes run this command during the deploy.

9. In a local Docker SDK environment, set up the scheduler jobs for the region:

    ```bash
    vendor/bin/console scheduler:setup
    ```

    This command creates the region jobs, for example `EU_consume-queue`. `docker/sdk up` does not create the jobs again when Jenkins already has jobs, so you must run this command manually. In a cloud environment, the `dynamic-store` and `production` install recipes run this command during the deploy.

10. In Jenkins, delete the old store jobs, for example `DE_consume-queue` and `DE_consume-other-cron-jobs`. The `scheduler:setup` command does not delete them. If you keep them, they continue to run with `APPLICATION_STORE=DE`. If the region keeps the vhost of the store, they also read the same queues as the region jobs.

{% info_block warningBox "Verification" %}

- Make sure your store is available at `https://yves.eu.mysprykershop.com` or `https://backoffice.eu.mysprykershop.com`.
- Make sure the store switcher is displayed on the Storefront.
- If store routing is enabled, make sure the Storefront URLs have the store prefix. For example, `https://yves.eu.mysprykershop.com/` redirects to `https://yves.eu.mysprykershop.com/DE/en`.
- Make sure Jenkins has only the region jobs, for example `EU_consume-queue`, and no store jobs, for example `DE_consume-queue`.

{% endinfo_block %}

Your shop is now running in DMS mode.

### Check if Dynamic Multistore is enabled

DMS is enabled in one of the following cases:

- The `SPRYKER_DYNAMIC_STORE_MODE` environment variable is `true`.
- The `SPRYKER_DYNAMIC_STORE_MODE` environment variable is not set, and the `config/Shared/stores.php` file does not exist.

To check it in the Back Office, go to **Administration** > **Stores**. If DMS is enabled, an **Edit** button is displayed next to each store.

## Disable Dynamic Multistore

{% info_block warningBox "Staging environment" %}
To avoid unexpected downtime and data loss, perform and test *all* of the following steps in a staging environment first.
{% endinfo_block %}





1. After disabling DMS, the basic domain structure will change from region to store for all the applications. To prevent negative SEO effects, set up the needed redirects.
2. DMS changes the structure of RabbitMQ messages. When you're ready for the migration, wait for all the remaining messages in the queue to be processed. When the queue is empty, enable the maintenance mode.
      (Expected downtime is limited to the deployment time, normally it takes less than 1hr)
3. Revert changes in deploy files to disable DMS:

Original environment variables section:

```yaml
SPRYKER_HOOK_BEFORE_DEPLOY: 'vendor/bin/install -r pre-deploy -vvv'
SPRYKER_HOOK_AFTER_DEPLOY: 'true'
SPRYKER_HOOK_INSTALL: 'vendor/bin/install -r dynamic-store --no-ansi -vvv'
SPRYKER_HOOK_DESTRUCTIVE_INSTALL: 'vendor/bin/install -r destructive --no-ansi -vvv'
SPRYKER_DYNAMIC_STORE_MODE: true
SPRYKER_YVES_HOST_EU: yves.eu.{{DOMAIN_ZONE}}
```

Updated environment variables section:

```yaml
SPRYKER_HOOK_BEFORE_DEPLOY: 'vendor/bin/install -r pre-deploy.dynamic-store-off -vvv'
SPRYKER_HOOK_AFTER_DEPLOY: 'true'
SPRYKER_HOOK_INSTALL: 'vendor/bin/install -r production.dynamic-store-off --no-ansi -vvv'
SPRYKER_HOOK_DESTRUCTIVE_INSTALL: 'vendor/bin/install -r destructive.dynamic-store-off --no-ansi -vvv'
SPRYKER_YVES_HOST_DE: de.{{DOMAIN_ZONE}}
SPRYKER_YVES_HOST_AT: at.{{DOMAIN_ZONE}}
```

Original regions section:

```yaml
regions:
  broker:
    namespace: eu-docker
  key_value_store:
    namespace: 1
  search:
    namespace: eu_search
```

Updated regions section:

```yaml
regions:
  stores:
    DE:
      services:
        broker:
          namespace: de_queue
        key_value_store:
          namespace: 1
        search:
          namespace: de_search
        session:
          namespace: 2
    AT:
      services:
        broker:
          namespace: at_queue
        key_value_store:
          namespace: 3
        search:
          namespace: at_search
        session:
          namespace: 4
```

6. Run a normal deploy for your server pipeline.

{% info_block warningBox "Verification" %}
- Make sure your store is available at `https://yves.de.mysprykershop.com` or `https://backoffice.de.mysprykershop.com`.
- Make sure the store switcher is *not* displayed on the Storefront.
{% endinfo_block %}
