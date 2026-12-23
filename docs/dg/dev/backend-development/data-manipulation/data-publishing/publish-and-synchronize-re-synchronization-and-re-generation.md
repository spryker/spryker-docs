---
title: "Publish and synchronize: Re-synchronization and re-generation"
description: Learn how to publish and synchronize repeated exports in Spryker. Optimize backend data handling for consistent and efficient data publishing.
last_updated: Dec 23, 2026
template: howto-guide-template
originalLink: https://documentation.spryker.com/2021080/docs/publish-and-synchronize-repeated-export
originalArticleId: f1d13f30-7763-4804-8674-e87edf95653f
redirect_from:
  - /docs/scos/dev/back-end-development/data-manipulation/data-publishing/publish-and-synchronize-repeated-export.html
  - /docs/dg/dev/backend-development/data-manipulation/data-publishing/publish-and-synchronize-repeated-export
related:
  - title: Publish and Synchronization
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/publish-and-synchronization.html
  - title: Implement Publish and Synchronization
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/implement-publish-and-synchronization.html
  - title: Handle data with Publish and Synchronization
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/handle-data-with-publish-and-synchronization.html
  - title: Adding publish events
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/add-publish-events.html
  - title: Implement event trigger publisher plugins
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/implement-event-trigger-publisher-plugins.html
  - title: Implement synchronization plugins
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/implement-synchronization-plugins.html
  - title: Debug listeners
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/debug-listeners.html
  - title: Publish and synchronize and multi-store shop systems
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/publish-and-synchronize-and-multi-store-shop-systems.html
  - title: Synchronization behavior - enabling multiple mappings
    link: docs/dg/dev/backend-development/data-manipulation/data-publishing/configurartion/mapping-configuration.html
---

The automatic execution of the Publish and Synchronize (P&S) process may not always address all of your use cases. In certain situations, you might need to manually re-synchronize or regenerate published data to ensure the correct information is available in Redis and Elasticsearch.

Example use cases:

- Refresh Redis and Elasticsearch with updated data for your shop frontend.

- Regenerate published data to correct issues after an import, ensuring the Storage and Search modules reflect the latest changes.

You can perform these actions manually using the instructions in the following sections.

## Data re-sync

Resynchronization is useful when Redis or Elasticsearch data is lost–for example, because of a flush operation. This command re-exports data from the Storage and Search tables into Redis and Elasticsearch.

Re-synchronize command:


```bash
vendor/bin/console sync:data
```

This command performs the following steps:

1. Reads aggregated data from the database tables used by Storage and Search modules.

2. Sends the data to RabbitMQ queues.

3. Proceed RabbitMQ and sync to Redis and Elasticsearch.

To synchronize a specific entity, include the resource name:

```bash
vendor/bin/console sync:data {resource_name}
```

Example:

```bash
vendor/bin/console sync:data cms_block
```

By default, `sync:data` exports data to all targets. If only Redis or only Elasticsearch needs to be re-synchronized, limit the export to one target with the `--target` (`-t`) option. This avoids queuing messages for a target that does not need them. The option is available in `spryker/synchronization` version 1.23.0 or later. The supported values are:

- `storage`: exports only the data synchronized to Redis or Valkey, using the plugins with the `sync.storage.` queue name prefix.
- `search`: exports only the data synchronized to Elasticsearch, using the plugins with the `sync.search.` queue name prefix.

Examples:

```bash
vendor/bin/console sync:data --target=storage
vendor/bin/console sync:data cms_block --target=search
vendor/bin/console sync:data cms_block 1,2,3 -t storage
```

If you pass an unsupported value, the command prints an error with the supported targets and exits with an error code.

To enable synchronization for a specific resource, you need to implement a corresponding sync plugin. For instructions, see [Implement synchronization plugins](/docs/dg/dev/backend-development/data-manipulation/data-publishing/implement-synchronization-plugins).

## Data re-generation

Re-generating data is helpful when you need to completely rebuild published content. For example, after a failed import or data corruption, you may want to overwrite the Storage and Search tables. Updates on Redis and Elasticsearch depend on `*storage` and `*_search` entities; if it was changed, data will be synced. If you need to sync all data, use `vendor/bin/console sync:data`.

Re-generate command:


```bash
vendor/bin/console publish:trigger-events
```

This command performs the following steps:

1. Re-generates data in the Storage and Search tables.

2. Updates records in Redis and Elasticsearch if the entity was changed.

To target a specific resource (entity), use the `-r` option:


```bash
vendor/bin/console publish:trigger-events -r {resource_name}
```

You can also specify one or more entity IDs using the `-i` option:


```bash
vendor/bin/console publish:trigger-events -r {resource_name} -i {ids}
```

Example:


```bash
vendor/bin/console publish:trigger-events -r availability -i 1,2
```

For each resource you want to re-publish, you need to implement a publisher plugin. For instructions, see [Implement synchronization plugins](/docs/dg/dev/backend-development/data-manipulation/data-publishing/implement-synchronization-plugins).