---
title: Install the Customer Item Numbers feature
description: Learn how to install the Customer Item Numbers feature, which lets B2B buyers find, order, and track products with their own item numbers.
last_updated: Dec 9, 2026
template: feature-integration-guide-template
---

<style>
  .post-content pre {
    white-space: pre;
    word-break: normal;
    overflow-x: auto;
  }
</style>

This document describes how to install the [Customer Item Numbers](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html) feature. The feature is part of the `ProductExperienceManagement` module.

## Prerequisites

Install the required features:

| NAME | VERSION | REQUIRED | INSTALLATION GUIDE |
| --- | --- | --- | --- |
| Spryker Core | {{page.release_tag}} | Required | [Install the Spryker Core feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-spryker-core-feature.html) |
| Company Account | {{page.release_tag}} | Required | [Install the Company Account feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-company-account-feature.html) |
| Product | {{page.release_tag}} | Required | [Install the Product feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-feature.html) |
| Search | {{page.release_tag}} | Required |  |
| Checkout | {{page.release_tag}} | Required | [Install the Checkout feature](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/install-features/install-the-checkout-feature.html) |
| Order Management | {{page.release_tag}} | Required | [Install the Order Management feature](/docs/pbc/all/order-management-system/latest/base-shop/install-and-upgrade/install-features/install-the-order-management-feature.html) |
| Quick Add to Cart | {{page.release_tag}} | Optional | [Install the Quick Add to Cart feature](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/install-features/install-the-quick-add-to-cart-feature.html) |
| Shopping Lists | {{page.release_tag}} | Optional | [Install the Shopping Lists feature](/docs/pbc/all/shopping-list-and-wishlist/latest/base-shop/install-and-upgrade/install-features/install-the-shopping-lists-feature.html) |
| Quotation Process | {{page.release_tag}} | Optional | [Install the Quotation Process feature](/docs/pbc/all/request-for-quote/latest/install-and-upgrade/install-features/install-the-quotation-process-feature.html) |
| Return Management | {{page.release_tag}} | Optional | [Install the Return Management feature](/docs/pbc/all/return-management/latest/base-shop/install-and-upgrade/install-the-return-management-feature.html) |
| Glue API: Products | {{page.release_tag}} | Optional | [Install the Product Glue API](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-glue-api/install-the-product-glue-api.html) |
| Glue API: Catalog | {{page.release_tag}} | Optional | [Install the Catalog Glue API](/docs/pbc/all/search/latest/base-shop/install-and-upgrade/install-features-and-glue-api/install-the-catalog-glue-api.html) |

## Install feature core

### 1) Install the required modules

```bash
composer require spryker-feature/product-experience-management:"{{page.release_tag}}" --update-with-dependencies
```

### 2) Set up configuration

#### Set the owner level

The owner level defines who shares one list of customer item numbers: a company, a company business unit, or a customer within a company. The default level is `company`. Set the level once, before the first import, because a change after go-live requires deleting, importing, and publishing all numbers again.

To use another level, extend the Shared module configuration:

**src/Pyz/Shared/ProductExperienceManagement/ProductExperienceManagementConfig.php**

```php
<?php

namespace Pyz\Shared\ProductExperienceManagement;

use SprykerFeature\Shared\ProductExperienceManagement\ProductExperienceManagementConfig as SprykerFeatureProductExperienceManagementConfig;

class ProductExperienceManagementConfig extends SprykerFeatureProductExperienceManagementConfig
{
    public function getCustomerItemNumberOwnerLevel(): string
    {
        return static::CUSTOMER_ITEM_NUMBER_OWNER_LEVEL_COMPANY_BUSINESS_UNIT;
    }
}
```

<div class="width-100">

| CONSTANT | VALUE | OWNER |
| --- | --- | --- |
| `CUSTOMER_ITEM_NUMBER_OWNER_LEVEL_COMPANY` | `company` | All company users of a company. Default. |
| `CUSTOMER_ITEM_NUMBER_OWNER_LEVEL_COMPANY_BUSINESS_UNIT` | `company_business_unit` | All company users of a company business unit. |
| `CUSTOMER_ITEM_NUMBER_OWNER_LEVEL_CUSTOMER` | `customer` | One customer within one company. |

</div>

#### Configure the search

The following optional settings of `SprykerFeature\Client\ProductExperienceManagement\ProductExperienceManagementConfig` control how the search matches the beginning of an item number:

| SETTING | DEFAULT | DESCRIPTION |
| --- | --- | --- |
| `getCustomerItemNumberSearchPrefixMatchLimit()` | `20` | Maximum number of prefix matches that the search moves to the top of the results. The exact match is not counted. |
| `getCustomerItemNumberSearchPrefixMinLength()` | `2` | Minimum length of the search text for prefix matches. A shorter text finds only an exact item number. |

#### Configure the limit per owner

The maximum number of active customer item numbers per owner is a Back Office setting. The module ships the setting in `resources/configuration/customer_item_number.configuration.yml`. Load it into the Back Office:

```bash
console configuration:sync
```

Until the setting is synchronized, `getCustomerItemNumberLimitPerOwner()` of `SprykerFeature\Zed\ProductExperienceManagement\ProductExperienceManagementConfig` returns the default value `20000`.

{% info_block warningBox "Verification" %}

In the Back Office, go to **Configuration&nbsp;> Catalog&nbsp;> Customer Item Numbers**. Make sure that the **Limits** group has the **Item Numbers per Owner** setting with the value `20000`.

{% endinfo_block %}

### 3) Set up database schema and transfer objects

Apply the database changes and generate the entity and transfer changes:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied in the database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_customer_item_number | table | created |
| spy_customer_item_number_search | table | created |
| spy_customer_item_number_storage | table | created |
| spy_sales_order_item.customer_item_number | column | created |
| spy_company.key | column | created |
| spy_company_business_unit.key | column | created |

{% endinfo_block %}

### 4) Add translations

1. Append the glossary data of the module, `vendor/spryker-feature/product-experience-management/data/import/glossary.csv`, to your glossary file. The file contains the permission name, the **Your item no.** label, the product details page form texts, and the error messages in `en_US` and `de_DE`. Example:

**data/import/common/common/glossary.csv**

```csv
permission.name.ManageCustomerItemNumbersPermissionPlugin,Manage customer item numbers,en_US
permission.name.ManageCustomerItemNumbersPermissionPlugin,Kundenartikelnummern verwalten,de_DE
product_experience_management.customer_item_number.label,Your item no.,en_US
product_experience_management.customer_item_number.label,Ihre Kundenartikelnr.,de_DE
product_experience_management.customer_item_number.form.save,Save,en_US
product_experience_management.customer_item_number.form.save,Speichern,de_DE
product_experience_management.customer_item_number.error.item_number_required,"Enter an item number.",en_US
product_experience_management.customer_item_number.error.item_number_required,"Geben Sie eine Kundenartikelnummer ein.",de_DE
```

2. Optional: to tell buyers that quick order accepts item numbers, change the quick order texts:

```csv
quick-order.input-label.sku.name,"SKU, name or your item no.",en_US
quick-order.input-label.sku.name,"SKU, Name oder Kundenartikelnr.",de_DE
quick-order.input.placeholder,"Search by SKU, name or your item no.",en_US
quick-order.input.placeholder,"Suche per SKU, Name oder Kundenartikelnr.",de_DE
```

3. Import the data and rebuild the Zed translation cache. The invoice and the order emails take the **Your item no.** label from the Zed translation files of the module.

```bash
console data:import glossary
console translator:generate-cache
```

### 5) Set up the permission

Company users need the **Manage customer item numbers** permission to create, change, and delete the numbers of their owner in the Storefront. Users without the permission see the numbers read-only.

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ManageCustomerItemNumbersPermissionPlugin | Allows a company user to manage the customer item numbers of their owner. | None | SprykerFeature\Shared\ProductExperienceManagement\Plugin\Permission |

</div>

Register the plugin in Zed and in the Client. The Client registration is required for the `can()` check in the Storefront.

**src/Pyz/Zed/Permission/PermissionDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Permission;

use Spryker\Zed\Permission\PermissionDependencyProvider as SprykerPermissionDependencyProvider;
use SprykerFeature\Shared\ProductExperienceManagement\Plugin\Permission\ManageCustomerItemNumbersPermissionPlugin;

class PermissionDependencyProvider extends SprykerPermissionDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\PermissionExtension\Dependency\Plugin\PermissionPluginInterface>
     */
    protected function getPermissionPlugins(): array
    {
        return [
            new ManageCustomerItemNumbersPermissionPlugin(),
        ];
    }
}
```

**src/Pyz/Client/Permission/PermissionDependencyProvider.php**

```php
<?php

namespace Pyz\Client\Permission;

use Spryker\Client\Permission\PermissionDependencyProvider as SprykerPermissionDependencyProvider;
use SprykerFeature\Shared\ProductExperienceManagement\Plugin\Permission\ManageCustomerItemNumbersPermissionPlugin;

class PermissionDependencyProvider extends SprykerPermissionDependencyProvider
{
    /**
     * @return array<\Spryker\Shared\PermissionExtension\Dependency\Plugin\PermissionPluginInterface>
     */
    protected function getPermissionPlugins(): array
    {
        return [
            new ManageCustomerItemNumbersPermissionPlugin(),
        ];
    }
}
```

To give the permission to the Admin role of new companies, add its key to the company role configuration:

**src/Pyz/Zed/CompanyRole/CompanyRoleConfig.php**

```php
<?php

namespace Pyz\Zed\CompanyRole;

use Spryker\Zed\CompanyRole\CompanyRoleConfig as SprykerCompanyRoleConfig;
use SprykerFeature\Shared\ProductExperienceManagement\Plugin\Permission\ManageCustomerItemNumbersPermissionPlugin;

class CompanyRoleConfig extends SprykerCompanyRoleConfig
{
    /**
     * @return array<string>
     */
    public function getAdminRolePermissionKeys(): array
    {
        return [
            ManageCustomerItemNumbersPermissionPlugin::KEY,
        ];
    }
}
```

Synchronize the permission plugins with the database, so that roles can get the new permission:

```bash
console setup:init-db
```

To assign the permission to the Admin roles of existing companies, add a row per role to the company role permission data and import it:

**data/import/common/common/company_role_permission.csv**

```csv
Acme_Admin,ManageCustomerItemNumbersPermissionPlugin,
```

```bash
console data:import company-role-permission
```

{% info_block warningBox "Verification" %}

Make sure that the Admin role of a company has the permission.

{% endinfo_block %}

### 6) Set up publish and synchronization

Customer item numbers are published to a separate search index, `customer_item_number`, with one document per number. The key-value storage holds one flag per owner, so that the shop sends no search request for owners without numbers.

1. Add the search source of the index:

**src/Pyz/Shared/SearchElasticsearch/SearchElasticsearchConfig.php**

```php
<?php

namespace Pyz\Shared\SearchElasticsearch;

use Spryker\Shared\SearchElasticsearch\SearchElasticsearchConfig as SprykerSearchElasticsearchConfig;

class SearchElasticsearchConfig extends SprykerSearchElasticsearchConfig
{
    /**
     * @var array<string>
     */
    protected const SUPPORTED_SOURCE_IDENTIFIERS = [
        'customer_item_number',
    ];
}
```

2. Add the publish queue and the synchronization queues to the queue configuration. If your project uses Symfony Messenger, add the same queues to the `getPublishQueueConfiguration()` and `getSynchronizationQueueConfiguration()` methods of `Pyz\Client\SymfonyMessenger\SymfonyMessengerConfig`.

**src/Pyz/Client/RabbitMq/RabbitMqConfig.php**

```php
<?php

namespace Pyz\Client\RabbitMq;

use Spryker\Client\RabbitMq\RabbitMqConfig as SprykerRabbitMqConfig;
use SprykerFeature\Shared\ProductExperienceManagement\ProductExperienceManagementConfig;

class RabbitMqConfig extends SprykerRabbitMqConfig
{
    /**
     * @return array<mixed>
     */
    protected function getPublishQueueConfiguration(): array
    {
        return [
            ProductExperienceManagementConfig::PUBLISH_CUSTOMER_ITEM_NUMBER,
        ];
    }

    /**
     * @return array<mixed>
     */
    protected function getSynchronizationQueueConfiguration(): array
    {
        return [
            ProductExperienceManagementConfig::CUSTOMER_ITEM_NUMBER_SYNC_SEARCH_QUEUE,
            ProductExperienceManagementConfig::CUSTOMER_ITEM_NUMBER_SYNC_STORAGE_QUEUE,
        ];
    }
}
```

3. Register the queue message processors:

**src/Pyz/Zed/Queue/QueueDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Queue;

use Spryker\Zed\Event\Communication\Plugin\Queue\EventQueueMessageProcessorPlugin;
use Spryker\Zed\Kernel\Container;
use Spryker\Zed\Queue\QueueDependencyProvider as SprykerDependencyProvider;
use Spryker\Zed\Synchronization\Communication\Plugin\Queue\SynchronizationSearchQueueMessageProcessorPlugin;
use Spryker\Zed\Synchronization\Communication\Plugin\Queue\SynchronizationStorageQueueMessageProcessorPlugin;
use SprykerFeature\Shared\ProductExperienceManagement\ProductExperienceManagementConfig;

class QueueDependencyProvider extends SprykerDependencyProvider
{
    /**
     * @param \Spryker\Zed\Kernel\Container $container
     *
     * @return array<\Spryker\Zed\Queue\Dependency\Plugin\QueueMessageProcessorPluginInterface>
     */
    protected function getProcessorMessagePlugins(Container $container): array
    {
        return [
            ProductExperienceManagementConfig::PUBLISH_CUSTOMER_ITEM_NUMBER => new EventQueueMessageProcessorPlugin(),
            ProductExperienceManagementConfig::CUSTOMER_ITEM_NUMBER_SYNC_SEARCH_QUEUE => new SynchronizationSearchQueueMessageProcessorPlugin(),
            ProductExperienceManagementConfig::CUSTOMER_ITEM_NUMBER_SYNC_STORAGE_QUEUE => new SynchronizationStorageQueueMessageProcessorPlugin(),
        ];
    }
}
```

4. Register the publisher and synchronization plugins:

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberWritePublisherPlugin | Publishes created, changed, and activated customer item numbers to the search table and creates the owner flag. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Publisher |
| CustomerItemNumberDeletePublisherPlugin | Removes deleted and deactivated customer item numbers from the search table, and the owner flag of an owner without active numbers. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Publisher |
| CustomerItemNumberPublisherTriggerPlugin | Allows publishing all customer item numbers with `publish:trigger-events -r customer_item_number`. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Publisher |
| CustomerItemNumberSearchSynchronizationDataBulkRepositoryPlugin | Allows synchronizing the search documents with `sync:data customer_item_number`. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Synchronization |
| CustomerItemNumberStorageSynchronizationDataBulkRepositoryPlugin | Allows synchronizing the owner flags with `sync:data customer_item_number`. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Synchronization |

</div>

**src/Pyz/Zed/Publisher/PublisherDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Publisher;

use Spryker\Zed\Publisher\PublisherDependencyProvider as SprykerPublisherDependencyProvider;
use SprykerFeature\Shared\ProductExperienceManagement\ProductExperienceManagementConfig;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Publisher\CustomerItemNumberDeletePublisherPlugin;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Publisher\CustomerItemNumberPublisherTriggerPlugin;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Publisher\CustomerItemNumberWritePublisherPlugin;

class PublisherDependencyProvider extends SprykerPublisherDependencyProvider
{
    /**
     * @return array<mixed>
     */
    protected function getPublisherPlugins(): array
    {
        return array_merge(
            $this->getCustomerItemNumberSearchPlugins(),
        );
    }

    /**
     * @return array<\Spryker\Zed\PublisherExtension\Dependency\Plugin\PublisherTriggerPluginInterface>
     */
    protected function getPublisherTriggerPlugins(): array
    {
        return [
            new CustomerItemNumberPublisherTriggerPlugin(),
        ];
    }

    /**
     * @return array<string, array<\Spryker\Zed\PublisherExtension\Dependency\Plugin\PublisherPluginInterface>>
     */
    protected function getCustomerItemNumberSearchPlugins(): array
    {
        return [
            ProductExperienceManagementConfig::PUBLISH_CUSTOMER_ITEM_NUMBER => [
                new CustomerItemNumberWritePublisherPlugin(),
                new CustomerItemNumberDeletePublisherPlugin(),
            ],
        ];
    }
}
```

**src/Pyz/Zed/Synchronization/SynchronizationDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Synchronization;

use Spryker\Zed\Synchronization\SynchronizationDependencyProvider as SprykerSynchronizationDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Synchronization\CustomerItemNumberSearchSynchronizationDataBulkRepositoryPlugin;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Synchronization\CustomerItemNumberStorageSynchronizationDataBulkRepositoryPlugin;

class SynchronizationDependencyProvider extends SprykerSynchronizationDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\SynchronizationExtension\Dependency\Plugin\SynchronizationDataPluginInterface>
     */
    protected function getSynchronizationDataPlugins(): array
    {
        return [
            new CustomerItemNumberSearchSynchronizationDataBulkRepositoryPlugin(),
            new CustomerItemNumberStorageSynchronizationDataBulkRepositoryPlugin(),
        ];
    }
}
```

The search and storage tables have no store column. `sync:data` sends their messages to the `synchronizationPool` queue pool, which `getCustomerItemNumberSynchronizationPoolName()` of `SprykerFeature\Zed\ProductExperienceManagement\ProductExperienceManagementConfig` returns. Make sure the pool exists in `getQueuePools()` of `Pyz\Client\RabbitMq\RabbitMqConfig`.

5. Set up the queues and the search index:

```bash
console queue:setup
console search:setup:sources
```

{% info_block warningBox "Verification" %}

Make sure that the `publish.customer_item_number`, `sync.search.customer_item_number`, and `sync.storage.customer_item_number` queues exist, and that the `{store}_customer_item_number` index exists for each store.

After you import customer item numbers in the next step, make sure the following data is published:

- The `{store}_customer_item_number` index contains one document per active customer item number, with the ID `customer_item_number:{ownerKey}:{idProductConcrete}`.
- The key-value storage contains the key `kv:customer_item_number:{ownerKey}` for each owner with at least one active number.

{% endinfo_block %}

### 7) Import data

The `customer-item-number` importer creates and updates customer item numbers. It never deletes them. The content of the `owner` column depends on the owner level:

| OWNER LEVEL | `owner` COLUMN | ADDITIONAL COLUMN |
| --- | --- | --- |
| `company` | `spy_company.key` | None |
| `company_business_unit` | `spy_company_business_unit.key` | None |
| `customer` | `spy_customer.customer_reference` | `company_key`: `spy_company.key` |

1. Prepare the import data. Use the example for your owner level.

Owner level `company` (default): one list per company.

**data/import/common/common/customer_item_number.csv**

```csv
owner,concrete_sku,customer_item_number
acme_corporation,011_30775359,ACME-1001
acme_corporation,012_25904598,ACME-1002
Ottom_ltd,011_30775359,OT-55-001
```

Owner level `company_business_unit`: one list per business unit. The same product can have a different number in each business unit.

**data/import/common/common/customer_item_number.csv**

```csv
owner,concrete_sku,customer_item_number
acme_corporation_Berlin,011_30775359,BER-1001
acme_corporation_Berlin,012_25904598,BER-1002
acme_corporation_Zurich,011_30775359,ZRH-55-001
```

Owner level `customer`: one list per customer within a company. The `company_key` column is required.

**data/import/common/common/customer_item_number.csv**

```csv
owner,company_key,concrete_sku,customer_item_number
DE--14,acme_corporation,011_30775359,JD-1001
DE--14,acme_corporation,012_25904598,JD-1002
DE--15,acme_corporation,011_30775359,MS-1001
```

| COLUMN | REQUIRED | DATA TYPE | DATA EXAMPLE | DATA EXPLANATION |
| --- | --- | --- | --- | --- |
| owner | ✓ | string | acme_corporation | Key of the owner: company key, business unit key, or customer reference. See the preceding table. |
| company_key | Only for the `customer` level | string | acme_corporation | Company of the customer. |
| concrete_sku | ✓ | string | 011_30775359 | SKU of the concrete product. |
| customer_item_number | ✓ | string | ACME-1001 | Customer item number. Up to 255 characters. |

2. Register the data import plugin:

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberDataImportPlugin | Imports customer item numbers. Creates a number or replaces the number of the owner for the product, and registers a publish event for each saved row. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataImport |

</div>

**src/Pyz/Zed/DataImport/DataImportDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataImport;

use Spryker\Zed\DataImport\DataImportDependencyProvider as SprykerDataImportDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataImport\CustomerItemNumberDataImportPlugin;

class DataImportDependencyProvider extends SprykerDataImportDependencyProvider
{
    /**
     * @return array<mixed>
     */
    protected function getDataImporterPlugins(): array
    {
        return [
            new CustomerItemNumberDataImportPlugin(),
        ];
    }
}
```

3. Add the import to your import configuration, after the company and product imports:

**data/import/local/full_EU.yml**

```yaml
    # ProductExperienceManagement
    - data_entity: customer-item-number
      source: data/import/common/common/customer_item_number.csv
```

4. Import the data:

```bash
console data:import customer-item-number
```

Each row is saved separately: a row with an error is reported, and the other rows are imported. For large files, run the import with debug mode turned off to keep the memory use flat.

{% info_block warningBox "Verification" %}

Make sure that the `spy_customer_item_number` table contains the imported numbers, with `is_active` set to `1` and `source` set to `import`.

{% endinfo_block %}

### 8) Set up search plugins

The search plugins find products by the customer item number of the logged-in company user and show the matched numbers in the suggestions.

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberSearchQueryExpanderPlugin | Finds the exact and prefix matches of the search text in the customer item numbers of the company user, and moves the mapped products to the top of the results. | Must be the last plugin of the stack. | SprykerFeature\Client\ProductExperienceManagement\Plugin\Search |
| CustomerItemNumberCompletionResultFormatterPlugin | Decorates the completion formatter: puts the matched customer item numbers first in the search suggestions. | None | SprykerFeature\Client\ProductExperienceManagement\Plugin\Search |
| CustomerItemNumberSuggestionByTypeResultFormatterPlugin | Decorates the suggestion-by-type formatter: adds the customer item number to the suggested products. | None | SprykerFeature\Client\ProductExperienceManagement\Plugin\Search |
| CustomerItemNumberSpellingSuggestionResultFormatterPlugin | Decorates the spelling suggestion formatter: returns no "Did you mean" suggestion when the search text is exactly a customer item number of the company user. | None | SprykerFeature\Client\ProductExperienceManagement\Plugin\Search |
| CustomerItemNumberProductConcreteCatalogSearchResultFormatterPlugin | Decorates the product concrete search formatter: adds the customer item number to the found concrete products. | None | SprykerFeature\Client\ProductExperienceManagement\Plugin\Search |
| CustomerItemNumberProductConcreteStorageSearchPlugin | Decorates the product concrete storage search: puts the products with a matching customer item number first and adds the customer item number to the found products. | None | SprykerFeature\Client\ProductExperienceManagement\Plugin\Catalog |

</div>

**src/Pyz/Client/Catalog/CatalogDependencyProvider.php**

```php
<?php

namespace Pyz\Client\Catalog;

use Spryker\Client\Catalog\CatalogDependencyProvider as SprykerCatalogDependencyProvider;
use Spryker\Client\Catalog\Plugin\SearchElasticsearch\ResultFormatter\ProductConcreteCatalogSearchResultFormatterPlugin;
use Spryker\Client\CatalogPriceProductConnector\Plugin\SearchElasticsearch\ResultFormatter\CurrencyAwareSuggestionByTypeResultFormatterPlugin;
use Spryker\Client\ProductStorage\Plugin\Catalog\ProductConcreteStorageSearchPlugin;
use Spryker\Client\SearchElasticsearch\Plugin\QueryExpander\FacetQueryExpanderPlugin;
use Spryker\Client\SearchElasticsearch\Plugin\ResultFormatter\CompletionResultFormatterPlugin;
use Spryker\Client\SearchElasticsearch\Plugin\ResultFormatter\SpellingSuggestionResultFormatterPlugin;
use Spryker\Client\SearchElasticsearch\Plugin\ResultFormatter\SuggestionByTypeResultFormatterPlugin;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\Catalog\CustomerItemNumberProductConcreteStorageSearchPlugin;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\Search\CustomerItemNumberCompletionResultFormatterPlugin;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\Search\CustomerItemNumberProductConcreteCatalogSearchResultFormatterPlugin;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\Search\CustomerItemNumberSearchQueryExpanderPlugin;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\Search\CustomerItemNumberSpellingSuggestionResultFormatterPlugin;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\Search\CustomerItemNumberSuggestionByTypeResultFormatterPlugin;

class CatalogDependencyProvider extends SprykerCatalogDependencyProvider
{
    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\QueryExpanderPluginInterface>
     */
    protected function createCatalogSearchQueryExpanderPlugins(): array
    {
        return [
            // ...
            new FacetQueryExpanderPlugin(),
            new CustomerItemNumberSearchQueryExpanderPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\ResultFormatterPluginInterface>
     */
    protected function createCatalogSearchResultFormatterPlugins(): array
    {
        return [
            // ...
            new CustomerItemNumberSpellingSuggestionResultFormatterPlugin(
                new SpellingSuggestionResultFormatterPlugin(),
            ),
        ];
    }

    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\QueryExpanderPluginInterface>
     */
    protected function createSuggestionQueryExpanderPlugins(): array
    {
        return [
            // ...
            new CustomerItemNumberSearchQueryExpanderPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\ResultFormatterPluginInterface>
     */
    protected function createSuggestionResultFormatterPlugins(): array
    {
        return [
            // ...
            new CustomerItemNumberCompletionResultFormatterPlugin(
                new CompletionResultFormatterPlugin(),
            ),
            new CustomerItemNumberSuggestionByTypeResultFormatterPlugin(
                new CurrencyAwareSuggestionByTypeResultFormatterPlugin(
                    new SuggestionByTypeResultFormatterPlugin(),
                ),
            ),
        ];
    }

    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\QueryExpanderPluginInterface>
     */
    protected function getProductConcreteCatalogSearchQueryExpanderPlugins(): array
    {
        return [
            // ...
            new CustomerItemNumberSearchQueryExpanderPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Client\SearchExtension\Dependency\Plugin\ResultFormatterPluginInterface>
     */
    protected function getProductConcreteCatalogSearchResultFormatterPlugins(): array
    {
        return [
            new CustomerItemNumberProductConcreteCatalogSearchResultFormatterPlugin(
                new ProductConcreteCatalogSearchResultFormatterPlugin(),
            ),
        ];
    }

    /**
     * @return array<\Spryker\Client\CatalogExtension\Dependency\Plugin\ProductConcreteStorageSearchPluginInterface>
     */
    protected function getProductConcreteStorageSearchPlugins(): array
    {
        return [
            new CustomerItemNumberProductConcreteStorageSearchPlugin(
                new ProductConcreteStorageSearchPlugin(),
            ),
        ];
    }
}
```

{% info_block infoBox "Decorators" %}

The formatter and storage search plugins of this feature wrap the core plugins. Each wrapped core plugin replaces the plain core plugin in its stack. Keep `CustomerItemNumberSearchQueryExpanderPlugin` after `FacetQueryExpanderPlugin` and all other query expanders.

{% endinfo_block %}

{% info_block warningBox "Verification" %}

Log in to the Storefront as a company user whose company has customer item numbers, for example `ACME-1001`. Make sure the following works:

- The search for `ACME-1001` returns the mapped product as the first result, without a "Did you mean" hint.
- The search suggestions for `ACME-10` show the matching item numbers first, and the matched products show **Your item no.** and the SKU.
- The search for `acme 1001` finds the same product.

Log out and search for `ACME-1001`. Make sure the shop shows the usual results without customer item numbers.

{% endinfo_block %}

### 9) Set up quick order plugins

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberQuickOrderProductConcreteExpanderPlugin | Adds the customer item numbers to the products of all quick order rows with one read. | None | SprykerFeature\Client\ProductExperienceManagement\Plugin\QuickOrder |
| CustomerItemNumberQuickOrderItemCollectionExpanderPlugin | Replaces customer item numbers in pasted text and in uploaded CSV files with the mapped SKUs. | None | SprykerFeature\Yves\ProductExperienceManagement\Plugin\QuickOrderPage |

</div>

**src/Pyz/Client/QuickOrder/QuickOrderDependencyProvider.php**

```php
<?php

namespace Pyz\Client\QuickOrder;

use Spryker\Client\QuickOrder\QuickOrderDependencyProvider as SprykerQuickOrderDependencyProvider;
use SprykerFeature\Client\ProductExperienceManagement\Plugin\QuickOrder\CustomerItemNumberQuickOrderProductConcreteExpanderPlugin;

class QuickOrderDependencyProvider extends SprykerQuickOrderDependencyProvider
{
    /**
     * @return array<\Spryker\Client\QuickOrderExtension\Dependency\Plugin\ProductConcreteExpanderPluginInterface>
     */
    protected function getProductConcreteExpanderPlugins(): array
    {
        return [
            new CustomerItemNumberQuickOrderProductConcreteExpanderPlugin(),
        ];
    }
}
```

**src/Pyz/Yves/QuickOrderPage/QuickOrderPageDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\QuickOrderPage;

use SprykerFeature\Yves\ProductExperienceManagement\Plugin\QuickOrderPage\CustomerItemNumberQuickOrderItemCollectionExpanderPlugin;
use SprykerShop\Yves\QuickOrderPage\QuickOrderPageDependencyProvider as SprykerQuickOrderPageDependencyProvider;

class QuickOrderPageDependencyProvider extends SprykerQuickOrderPageDependencyProvider
{
    /**
     * @return array<\SprykerShop\Yves\QuickOrderPageExtension\Dependency\Plugin\QuickOrderItemCollectionExpanderPluginInterface>
     */
    protected function getQuickOrderItemCollectionExpanderPlugins(): array
    {
        return [
            new CustomerItemNumberQuickOrderItemCollectionExpanderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

As a company user with customer item numbers, go to the **Quick Order** page and make sure the following works:

- Typing `ACME-1001` in a row suggests the mapped product with **Your item no.**.
- Pasting `ACME-1001,2` adds a row with the mapped product and the quantity 2.
- The row shows the customer item number and the SKU.

{% endinfo_block %}

### 10) Set up the product details page widgets and routes

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberProductWidget | Shows the customer item number of the company user on the product details page. Shows the edit and delete controls to users with the **Manage customer item numbers** permission. | None | SprykerFeature\Yves\ProductExperienceManagement\Widget |
| CustomerItemNumberBatchWidget | Reads the customer item numbers of the company user for all items of a cart, a shopping list, or a quote request with one read. Renders nothing. | None | SprykerFeature\Yves\ProductExperienceManagement\Widget |
| CustomerItemNumberRouteProviderPlugin | Adds the `customer-item-number/save` and `customer-item-number/delete` POST routes. | None | SprykerFeature\Yves\ProductExperienceManagement\Plugin\Router |

</div>

**src/Pyz/Yves/ShopApplication/ShopApplicationDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\ShopApplication;

use SprykerFeature\Yves\ProductExperienceManagement\Widget\CustomerItemNumberBatchWidget;
use SprykerFeature\Yves\ProductExperienceManagement\Widget\CustomerItemNumberProductWidget;
use SprykerShop\Yves\ShopApplication\ShopApplicationDependencyProvider as SprykerShopApplicationDependencyProvider;

class ShopApplicationDependencyProvider extends SprykerShopApplicationDependencyProvider
{
    /**
     * @return array<string>
     */
    protected function getGlobalWidgets(): array
    {
        return [
            CustomerItemNumberProductWidget::class,
            CustomerItemNumberBatchWidget::class,
        ];
    }
}
```

**src/Pyz/Yves/Router/RouterDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\Router;

use Spryker\Yves\Router\RouterDependencyProvider as SprykerRouterDependencyProvider;
use SprykerFeature\Yves\ProductExperienceManagement\Plugin\Router\CustomerItemNumberRouteProviderPlugin;

class RouterDependencyProvider extends SprykerRouterDependencyProvider
{
    /**
     * @return array<\Spryker\Yves\RouterExtension\Dependency\Plugin\RouteProviderPluginInterface>
     */
    protected function getRouteProvider(): array
    {
        return [
            new CustomerItemNumberRouteProviderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Log in as a company user with the **Manage customer item numbers** permission and open a concrete product. Make sure the following works:

- Under the SKU, the page shows **Your item no.** with an **Edit** link, or a **Set your item no.** link when the product has no number.
- After you save a new number, a success message is shown, and the number is shown after the next page view.
- After you delete the number and confirm, a success message is shown, and the product shows **Set your item no.** again.

Log in as a company user without the permission. Make sure that the number is shown without the edit and delete controls.

{% endinfo_block %}

### 11) Set up the order plugins

At order placement, the shop stores the customer item number of each order item in `spy_sales_order_item.customer_item_number`. The order history page and the company orders page can search orders by this number.

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberOrderExpanderPreSavePlugin | Sets the customer item number that is valid at placement on every new order item. Does not change the items of an amended order that already have a number. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Sales |
| CustomerItemNumberOrderSearchQueryExpanderPlugin | Adds the order item join and the condition for the `customerItemNumber` order search type. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Sales |
| CustomerItemNumberOrderSearchTypeProviderPlugin | Adds the **Your item no.** search type to the order search form. | None | SprykerFeature\Yves\ProductExperienceManagement\Plugin\CustomerPage |

</div>

**src/Pyz/Zed/Sales/SalesDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Sales;

use Spryker\Zed\Sales\SalesDependencyProvider as SprykerSalesDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Sales\CustomerItemNumberOrderExpanderPreSavePlugin;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\Sales\CustomerItemNumberOrderSearchQueryExpanderPlugin;

class SalesDependencyProvider extends SprykerSalesDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\SalesExtension\Dependency\Plugin\OrderExpanderPreSavePluginInterface>
     */
    protected function getOrderExpanderPreSavePlugins(): array
    {
        return [
            new CustomerItemNumberOrderExpanderPreSavePlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\SalesExtension\Dependency\Plugin\SearchOrderQueryExpanderPluginInterface>
     */
    protected function getOrderSearchQueryExpanderPlugins(): array
    {
        return [
            new CustomerItemNumberOrderSearchQueryExpanderPlugin(),
        ];
    }
}
```

**src/Pyz/Yves/CustomerPage/CustomerPageDependencyProvider.php**

```php
<?php

namespace Pyz\Yves\CustomerPage;

use SprykerFeature\Yves\ProductExperienceManagement\Plugin\CustomerPage\CustomerItemNumberOrderSearchTypeProviderPlugin;
use SprykerShop\Yves\CustomerPage\CustomerPageDependencyProvider as SprykerShopCustomerPageDependencyProvider;

class CustomerPageDependencyProvider extends SprykerShopCustomerPageDependencyProvider
{
    /**
     * @return array<\SprykerShop\Yves\CustomerPageExtension\Dependency\Plugin\OrderSearchTypeProviderPluginInterface>
     */
    protected function getOrderSearchTypeProviderPlugins(): array
    {
        return [
            new CustomerItemNumberOrderSearchTypeProviderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

As a company user with customer item numbers, place an order with a mapped product. Make sure the following works:

- The `spy_sales_order_item.customer_item_number` column of the order item contains the number.
- The order details page shows **Your item no.** for the item.
- On the order history page, the search type **Your item no.** with the number finds the order.
- After you change the number of the product, the order still shows the number that was valid at placement.

{% endinfo_block %}

### 12) Set up the Storefront API

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerItemNumberConcreteProductsResourceBulkExpanderPlugin | Sets the `customerItemNumber` attribute on all concrete products of a response with one read. | None | SprykerFeature\Glue\ProductExperienceManagement\Plugin\ProductsRestApi |

</div>

**src/Pyz/Glue/ProductsRestApi/ProductsRestApiDependencyProvider.php**

```php
<?php

namespace Pyz\Glue\ProductsRestApi;

use Spryker\Glue\ProductsRestApi\ProductsRestApiDependencyProvider as SprykerProductsRestApiDependencyProvider;
use SprykerFeature\Glue\ProductExperienceManagement\Plugin\ProductsRestApi\CustomerItemNumberConcreteProductsResourceBulkExpanderPlugin;

class ProductsRestApiDependencyProvider extends SprykerProductsRestApiDependencyProvider
{
    /**
     * @return array<\Spryker\Glue\ProductsRestApiExtension\Dependency\Plugin\ConcreteProductsResourceBulkExpanderPluginInterface>
     */
    protected function getConcreteProductsResourceBulkExpanderPlugins(): array
    {
        return [
            new CustomerItemNumberConcreteProductsResourceBulkExpanderPlugin(),
        ];
    }
}
```

The module adds the `customerItemNumber` property to the `concrete-products` resource schema. Generate the Storefront API resources:

```bash
GLUE_APPLICATION=GLUE_STOREFRONT glue api:generate
GLUE_APPLICATION=GLUE_STOREFRONT glue cache:clear
```

The catalog search and the search suggestions need no additional plugin: the search plugins from step 8 also run for the Storefront API.

{% info_block warningBox "Verification" %}

Get an access token for a company user with customer item numbers. Make sure the following works:

- `GET /concrete-products/011_30775359` returns `"customerItemNumber": "ACME-1001"` in the attributes.
- `GET /catalog-search-suggestions?q=ACME-1001` returns the mapped product with `customerItemNumber`.
- `GET /catalog-search?q=ACME&include=abstract-products,concrete-products` and `GET /catalog-search-suggestions?q=ACME&include=abstract-products,concrete-products` return the included `concrete-products` with `customerItemNumber` in the attributes. Include `abstract-products` as well, because `include=concrete-products` alone returns no concrete products.
- The same requests without an access token return no `customerItemNumber` value.

{% endinfo_block %}

### 13) Set up the Back Office management pages

Shop operators can manage customer item numbers directly in the Back Office when a bulk import is unnecessary. For example, they can correct a number reported by a buyer, add a number for a buyer who does not maintain their own numbers, or check which number a company currently uses for a product. The list, create, and edit pages ship with the `ProductExperienceManagement` module, together with the navigation item that makes them reachable. The module's `Communication/navigation.xml` declares **Catalog&nbsp;<span aria-label="and then">></span> Customer Item Numbers** and, below it, the invisible entries for the create and edit pages that the breadcrumbs and page titles use. Zed collects `navigation.xml` from every installed module, so you do not add an entry for these pages to `config/Zed/navigation.xml`.

1. Rebuild the navigation cache so the menu picks up the new item:

```bash
console navigation:cache:remove
console navigation:build-cache
```

2. Build the Back Office assets:

```bash
console frontend:zed:build
```

{% info_block warningBox "Verification" %}

In the Back Office, go to **Catalog&nbsp;> Customer Item Numbers**. Make sure the following works:

- The list opens and shows the imported numbers from step 7.
- The owner columns match your owner level: `Company` only for `company`, `Company` and `Business unit` for `company_business_unit`, and `Company` and `Customer` for `customer`.
- **Add item number** opens the create page, and the **COMPANY** and **PRODUCT** fields return suggestions after you type two characters.
- **Edit** in a row opens the edit page with the owner and the product shown as text.
- On the create page, selecting an owner and a product that already have a number shows a warning that names that number, before anything is typed into the item number field. Entering a different number extends the warning with what saving would change it to. At the `company_business_unit` and `customer` owner levels, the warning appears only once the business unit or the customer is selected too.

{% endinfo_block %}

The pages rely on the following packages:

<div class="width-100">

| PACKAGE | PURPOSE |
| --- | --- |
| `spryker/company-gui` | Provides the company autocomplete of the create page and the filter, and the company page the list links to. |
| `spryker/company-business-unit-gui` | Provides the business unit autocomplete and the business unit page, used at the `company_business_unit` owner level. |
| `spryker/product-management` | Optional, and not installed with the feature. Without it, the product SKU in the list is still a link, but the product variant page it points to does not exist. |

</div>

Install `spryker/product-management` separately if you want the product link to resolve.

To restrict the pages to specific Back Office roles, add ACL rules for every controller the pages call. One rule covers the pages themselves, but the autocompletes of the create page and of the list filters are served by other controllers, in two other bundles. A role that has only the first rule opens the pages and then gets empty suggestion lists, which makes the create page impossible to complete, because **COMPANY** and **PRODUCT** are required.

<div class="width-100">

| BUNDLE | CONTROLLER | SERVES |
| --- | --- | --- |
| `product-experience-management` | `customer-item-number` | The list, the create and edit pages, and the activate and deactivate actions. |
| `product-experience-management` | `suggest` | The product autocomplete of the create page, and the customer autocomplete at the `customer` owner level. |
| `company-gui` | `suggest` | The company autocomplete of the create page and of the list filter. |
| `company-business-unit-gui` | `suggest` | The business unit autocomplete of the create page and of the list filter, at the `company_business_unit` owner level. |

</div>

For details, see [Create user roles](/docs/pbc/all/user-management/latest/base-shop/manage-in-the-back-office/manage-user-roles/create-user-roles.html).

The labels, buttons, and messages of the pages come from the Zed translation files of the module, not from the glossary. They still need `console translator:generate-cache` from step 4, which builds the translation cache they are read from.

For how to work with the pages, see [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers.html).

## Install feature frontend

### 1) Set up the templates

The Storefront templates of the core modules include the customer item number molecules of the `ProductExperienceManagement` module with `ignore missing`. They need no changes when your project uses the core templates. Update the core modules to the versions of the current release to get these includes.

If your project overrides one of the following templates, add the include to your template. The `customer-item-number` molecule renders **Your item no.: {number}** and renders nothing for an empty value.

| MODULE | TEMPLATE | PAGE |
| --- | --- | --- |
| ProductDetailPage | `molecules/product-configurator/product-configurator.twig` | Product details page |
| CatalogPage | `molecules/suggestion-product/suggestion-product.twig` | Search suggestions. See [Font size and colour](#font-size-and-colour). |
| QuickOrderPage | `molecules/quick-order-row-partial/quick-order-row-partial.twig` | Quick order row. See [Quick order page](#quick-order-page). |
| ProductSearchWidget | `molecules/products-list/products-list.twig` | Quick order and cart quick add autocomplete |
| CartPage | `molecules/product-cart-item/product-cart-item.twig`, `molecules/product-cart-items-list/product-cart-items-list.twig`, `templates/page-layout-cart-preview/page-layout-cart-preview.twig` | Cart page and cart preview. See [Cart page memoization](#cart-page-memoization). |
| CheckoutPage | `views/shipment/shipment.twig`, `views/summary/summary.twig`, `molecules/summary-node/summary-node.twig` | Checkout shipment and summary steps. See [Pages that render items with an embed](#pages-that-render-items-with-an-embed). |
| ProductPackagingUnitWidget | `molecules/summary-product-packaging-unit-node/summary-product-packaging-unit-node.twig`, `molecules/summary-product-packaging-unit-node-by-default/summary-product-packaging-unit-node-by-default.twig` | Checkout item rows |
| ShoppingListPage | `molecules/shopping-list/shopping-list.twig`, `views/print-shopping-list/print-shopping-list.twig` | Shopping list and print view |
| QuoteRequestPage | `organisms/product-and-shipment-view/product-and-shipment-view.twig` | Quote request details |
| CustomerPage | `molecules/order-detail-table/order-detail-table.twig`, `molecules/order-table-products/order-table-products.twig` | Order details and order history |
| SalesReturnPage | `molecules/return-product-item/return-product-item.twig` | Create return |

The following examples show the patterns that the core templates use. Font and colour, pages that render items with an `embed`, the cart page, and the quick order page need extra steps, which are described after the examples.

On the product details page, render the widget under the SKU:

```twig
{% raw %}
{% widget 'CustomerItemNumberProductWidget' args [data.product] only %}{% endwidget %}
{% endraw %}
```

On pages with several items, read the numbers of all items once with the batch widget, then pass one number per item to the molecule:

```twig
{% raw %}
{% set customerItemNumberWidget = findWidget('CustomerItemNumberBatchWidget', [data.cartItems]) %}
{% set customerItemNumbers = customerItemNumberWidget ? customerItemNumberWidget.customerItemNumbers : [] %}

{% for cartItem in data.cartItems %}
    {% include molecule('customer-item-number', 'ProductExperienceManagement') ignore missing with {
        data: {
            customerItemNumber: customerItemNumbers[cartItem.id] | default(null),
        },
    } only %}
{% endfor %}
{% endraw %}
```

On order pages, show the number stored on the order item:

```twig
{% raw %}
{% include molecule('customer-item-number', 'ProductExperienceManagement') ignore missing with {
    data: {
        customerItemNumber: item.customerItemNumber,
    },
} only %}
{% endraw %}
```

#### Font size and colour

The `customer-item-number` molecule renders `<small class="text-secondary">`, so it is smaller than the text around it and does not follow the SKU line of the page. The `customer-item-number-suggestion-product` molecule starts with a `<br>`, which adds an empty line above the number in the search suggestions. To show the number in the same size and colour as the SKU, wrap the molecule in an element that has the typography of the SKU line, and let the `<small>` element inherit it:

```scss
&__customer-item-number {
    // Use the typography and the colour of the SKU line of the page.
    @include typography(label-sm);
    color: var(--text-secondary);

    small {
        font: inherit;
        color: inherit;
    }
}
```

In the search suggestions, hide the leading line break:

```scss
.customer-item-number-suggestion-product > span > br:first-child {
    display: none;
}
```

On the cart page, render the molecule in an element with the `{% raw %}{{ config.name }}{% endraw %}__meta-item` class, so that it follows the meta line of the cart item. On the other pages, wrap it in an element of your own, for example `{% raw %}<div class="{{ config.name }}__customer-item-number">{% endraw %}`, and add the styles to the component that contains it.

#### Pages that render items with an embed

The checkout shipment and summary steps render each item through `{% raw %}{% embed molecule('product-card-item') %}{% endraw %}`. Because the embed uses `only`, the molecule cannot read the variables of the page. Read the numbers of all items of the page once, pass the number of the item in the `embed` hash, and render the molecule inside the block that renders the item name:

```twig
{% raw %}
{% set pageCartItems = [] %}
{% for shipmentGroup in data.shipmentGroups %}
    {% set pageCartItems = pageCartItems | merge(shipmentGroup.cartItems) %}
{% endfor %}

{% set customerItemNumberWidget = findWidget('CustomerItemNumberBatchWidget', [pageCartItems]) %}
{% set customerItemNumbers = customerItemNumberWidget ? customerItemNumberWidget.customerItemNumbers : [] %}

{% for cartItem in shipmentGroup.items %}
    {% embed molecule('product-card-item') with {
        data: {
            listItem: cartItem,
        },
        embed: {
            customerItemNumber: customerItemNumbers[cartItem.id] | default(null),
        },
    } only %}
        {% block title %}
            {{ parent() }}

            {% include molecule('customer-item-number', 'ProductExperienceManagement') ignore missing with {
                data: {
                    customerItemNumber: embed.customerItemNumber,
                },
            } only %}
        {% endblock %}
    {% endembed %}
{% endfor %}
{% endraw %}
```

Call the batch widget once with the items of all shipment groups. If you call it for each shipment group, the page sends one request for each group.

#### Cart page memoization

The `product-cart-items-list` molecule memoizes the rendered rows. A memoized row is reused as long as the values of its memo key are unchanged, so a change of a customer item number does not show up in a row that is already cached. Add the number of the item to the list of values the memo key is built from, and pass it to the item in both the widget and the no-widget branches:

```twig
{% raw %}
{% set customerItemNumberWidget = findWidget('CustomerItemNumberBatchWidget', [data.cartItems]) %}
{% set customerItemNumbers = customerItemNumberWidget ? customerItemNumberWidget.customerItemNumbers : [] %}

{# Add the following value to the existing list of memo arguments of the row: #}
customerItemNumbers[cartItem.id] | default(null),

{# Pass the number to the product-cart-item molecule: #}
customerItemNumber: customerItemNumbers[cartItem.id] | default(null),
{% endraw %}
```

Inside an `embed` of the list, pass `customerItemNumbers` in the `embed` hash and read it as `embed.customerItemNumbers[cartItem.id]`.

#### Quick order page

The `quick-order-row-partial` molecule renders the number in its `productDetails` block. If your project overrides the styles of the quick order row, make sure that the block takes the full width of the row and does not change the height of the row. Otherwise, the product field is no longer on the same line as the merchant, quantity, and price columns. For example:

**src/Pyz/Yves/QuickOrderPage/Theme/default/components/molecules/quick-order-row-partial/quick-order-row-partial.scss**

```scss
&__product-details {
    flex: 0 0 100%;
    padding: 0 rem(12) rem(6);
}
```

**src/Pyz/Yves/QuickOrderPage/Theme/default/components/molecules/quick-order-row/quick-order-row.scss**

```scss
position: relative;

&:has(.quick-order-row-partial__product-details) {
    margin-bottom: rem(20);
}

.quick-order-row-partial__product-details {
    position: absolute;
    top: 100%;
    left: rem(4);
    flex: none;
    padding: 0;
    margin-top: rem(-6);
}
```

Rebuild the Yves assets after you change the styles. See [Build the frontend](#3-build-the-frontend).

### 2) Show customer item numbers in the invoice and the order emails

The invoice and the order emails show the number stored on the order item. The module provides two Zed partials that render nothing when an item has no number:

| PARTIAL | USE |
| --- | --- |
| `@ProductExperienceManagement/Partials/order-item-customer-item-number.twig` | HTML documents, for example the invoice. Takes `orderItem` and an optional `cssClass`. |
| `@ProductExperienceManagement/Partials/mail/order-item-customer-item-number.html.twig` | HTML emails. Takes `orderItem`. |
| `@ProductExperienceManagement/Partials/mail/order-item-customer-item-number.text.twig` | Text emails. Takes `orderItem`. |

Add the partial under the item name of your invoice template. Repeat it for the bundle rows and the bundled items:

**src/Pyz/Zed/SalesInvoice/Presentation/Invoice/invoice.twig**

```twig
{% raw %}
<td>
    {{ item.name }}
    {% include '@ProductExperienceManagement/Partials/order-item-customer-item-number.twig' ignore missing with {
        orderItem: item,
        cssClass: 'text-small',
    } only %}
</td>
{% endraw %}
```

If your order emails render the items from CMS blocks, add the number to the item loop of each email block, for example `cms-block-email--order-confirmation--html` and `cms-block-email--order-shipped--html`:

```twig
{% raw %}
{% if item.customerItemNumber %}
    <p>{{ 'product_experience_management.customer_item_number.label' | trans }}: {{ item.customerItemNumber }}</p>
{% endif %}
{% endraw %}
```

Import the changed CMS blocks:

```bash
console data:import cms-block
```

### 3) Build the frontend

The `customer-item-number-form` molecule of the product details page has its own script, and the template changes of the previous steps can include styles. Build the Yves assets:

```bash
console frontend:yves:build
```

In an environment where the frontend dependencies are not installed yet, install them first:

```bash
console frontend:project:install-dependencies
console frontend:yves:build
```

{% info_block warningBox "Verification" %}

As a company user with customer item numbers, make sure that **Your item no.** is shown for mapped products on the following pages:

- Cart page and cart preview
- Checkout shipment and summary steps
- Shopping list and shopping list print view
- Quote request details
- Invoice and order confirmation email of an order with a mapped product

{% endinfo_block %}

## Troubleshooting

| SYMPTOM | CAUSE | SOLUTION |
| --- | --- | --- |
| An import row fails with `Company with key "..." not found.` | The `owner` column does not match the owner level, or the company has no key. | Use the key of the configured level. See [Import data](#7-import-data). |
| A Storefront save returns an access error for a Company Admin. | The permission is not synchronized or not assigned to the role. | Synchronize the permission and assign it. See [Set up the permission](#5-set-up-the-permission). |
| No `customer_item_number` index after `search:setup:sources`. | The source is missing in `SUPPORTED_SOURCE_IDENTIFIERS`. | See [Set up publish and synchronization](#6-set-up-publish-and-synchronization). |
| `sync:data customer_item_number` fails with `SynchronizationQueuePoolNotFoundException`. | The queue pool of `getCustomerItemNumberSynchronizationPoolName()` does not exist. | Add the pool to `getQueuePools()` of `RabbitMqConfig`. |
| Imported numbers are not found in the search. | No worker processed the `publish.customer_item_number` queue. | Run the queue worker, or run `console publish:trigger-events -r customer_item_number`. |
| The search does not find a product by its customer item number. | `CustomerItemNumberSearchQueryExpanderPlugin` is missing, or it is not the last query expander. | See [Set up search plugins](#8-set-up-search-plugins). |
| Quick order shows no customer item numbers for a customer. | The customer has no default company user, so the session has no company user. | Select a company user, or set a default company user for the customer. |
| Search documents or owner flags remain after a company, business unit, customer, or product is deleted. | Database cascade deletes trigger no publish events. | Delete the orphaned rows of `spy_customer_item_number_search` and `spy_customer_item_number_storage` through Propel, so that the unpublish events run. Do not run `sync:data` before the cleanup. |
