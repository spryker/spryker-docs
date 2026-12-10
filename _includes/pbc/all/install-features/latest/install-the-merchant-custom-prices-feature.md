

## Install feature core

### Prerequisites

Install the required features:

| NAME | VERSION |
| --- | --- |
| Spryker Core | {{page.release_tag}} |
| Merchant | {{page.release_tag}} |
| Merchant Contracts | {{page.release_tag}} |
| Prices | {{page.release_tag}} |
| Product | {{page.release_tag}} |

### 1) Install the required modules

Install the required modules using Composer:

```bash
composer require spryker-feature/merchant-custom-prices:"{{page.release_tag}}" --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure that the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| PriceProductMerchantRelationship | vendor/spryker/price-product-merchant-relationship |
| PriceProductMerchantRelationshipDataImport | vendor/spryker/price-product-merchant-relationship-data-import |
| PriceProductMerchantRelationshipGui | vendor/spryker/price-product-merchant-relationship-gui |
| PriceProductMerchantRelationshipStorage | vendor/spryker/price-product-merchant-relationship-storage |

{% endinfo_block %}

### 2) Set up database schema

Adjust the schema definition so that entity changes can trigger events:

| AFFECTED ENTITY | TRIGGERED EVENTS |
| --- | --- |
| spy_price_product_merchant_relationship | Entity.spy_price_product_merchant_relationship.create<br>Entity.spy_price_product_merchant_relationship.update<br>Entity.spy_price_product_merchant_relationship.delete |
| spy_merchant_relationship_to_company_business_unit | Entity.spy_merchant_relationship_to_company_business_unit.create<br>Entity.spy_merchant_relationship_to_company_business_unit.update<br>Entity.spy_merchant_relationship_to_company_business_unit.delete |

**src/Pyz/Zed/PriceProductMerchantRelationship/Persistence/Propel/Schema/spy_price_product_merchant_relationship.schema.xml**

```xml
<?xml version="1.0"?>
<database xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
		name="zed"
		xsi:noNamespaceSchemaLocation="http://static.spryker.com/schema-01.xsd"
		namespace="Orm\Zed\PriceProductMerchantRelationship\Persistence"
		package="src.Orm.Zed.PriceProductMerchantRelationship.Persistence">

	<table name="spy_price_product_merchant_relationship">
		<behavior name="event">
			<parameter name="spy_price_product_merchant_relationship_all" column="*"/>
		</behavior>
    </table>

</database>
```

The events of `spy_merchant_relationship_to_company_business_unit` let the event subscriber of step 3 publish the merchant relationship prices of a company business unit when you assign it to a merchant relationship or remove it from one:

**src/Pyz/Zed/MerchantRelationship/Persistence/Propel/Schema/spy_merchant_relationship.schema.xml**

```xml
<?xml version="1.0"?>
<database xmlns="spryker:schema-01" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          name="zed"
          xsi:schemaLocation="spryker:schema-01 https://static.spryker.com/schema-01.xsd"
          namespace="Orm\Zed\MerchantRelationship\Persistence"
          package="src.Orm.Zed.MerchantRelationship.Persistence">

    <table name="spy_merchant_relationship_to_company_business_unit">
        <behavior name="event">
            <parameter name="spy_merchant_relationship_to_company_business_unit_all" column="*"/>
        </behavior>
    </table>

</database>
```

Run the following commands:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure that the following changes in transfer objects have been applied:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| PriceProductMerchantRelationshipStorageTransfer | class | created | src/Generated/Shared/Transfer/PriceProductMerchantRelationshipStorageTransfer.php |
| PriceProductDimensionTransfer.idMerchantRelationship | property | added | src/Generated/Shared/Transfer/PriceProductDimensionTransfer.php |

{% endinfo_block %}

{% info_block warningBox "Verification" %}

Make sure that the following changes have been applied by checking your database.

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_price_product_merchant_relationship | table | created |
| spy_price_product_concrete_merchant_relationship_storage | table | created |
| spy_price_product_abstract_merchant_relationship_storage | table | created |

{% endinfo_block %}

{% info_block warningBox "Verification" %}

Make sure that the changes were implemented successfully. For this purpose, trigger the following methods and check that the above events have been triggered as well:

| CLASS PATH | METHOD NAME |
| --- | --- |
| src/Orm/Zed/PriceProductMerchantRelationship/Persistence/Base/SpyPriceProductMerchantRelationship.php | prepareSaveEventName()<br>addSaveEventToMemory()  <br>addDeleteEventToMemory()|
| src/Orm/Zed/MerchantRelationship/Persistence/Base/SpyMerchantRelationshipToCompanyBusinessUnit.php | prepareSaveEventName()<br>addSaveEventToMemory()<br>addDeleteEventToMemory() |

{% endinfo_block %}

### 3) Configure export to the key-value store (Redis or Valkey)

{% info_block infoBox %}

This step publishes created, updated, and deleted prices to the `spy_price_product_abstract_merchant_relationship_storage` and `spy_price_product_concrete_merchant_relationship_storage` tables and synchronizes the data to the key-value store (Redis or Valkey).

{% endinfo_block %}

#### Set up event listeners

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| PriceProductMerchantRelationshipStorageEventSubscriber | Registers listeners that are responsible for publishing merchant prices to storage when a related entity changes. | None | Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Event\Subscriber |

**src/Pyz/Zed/Event/EventDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Event;

use Spryker\Zed\Event\Dependency\EventSubscriberCollectionInterface;
use Spryker\Zed\Event\EventDependencyProvider as SprykerEventDependencyProvider;
use Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Event\Subscriber\PriceProductMerchantRelationshipStorageEventSubscriber;

class EventDependencyProvider extends SprykerEventDependencyProvider
{
    public function getEventSubscriberCollection(): EventSubscriberCollectionInterface
    {
        $eventSubscriberCollection = parent::getEventSubscriberCollection();
        $eventSubscriberCollection->add(new PriceProductMerchantRelationshipStorageEventSubscriber());

        return $eventSubscriberCollection;
    }
}
```

{% info_block warningBox "Verification" %}

After you import data in [Import data](#import-price-product-merchant-relationships), make sure that the imported prices are exported to the key-value store (Redis or Valkey). After you add the price form plugins in [Set up behavior](#set-up-merchant-relationship-related-price-handling), make sure that prices you create, update, or delete in the Back Office are exported to or removed from the key-value store.

| STORAGE TYPE                      | TARGET ENTITY | EXAMPLE EXPECTED DATA IDENTIFIER |
|-----------------------------------| --- | --- |
| Key-value store (Redis or Valkey) | Product Abstract Price | kv:price_product_abstract_merchant_relationship:de:1:1 |
| Key-value store (Redis or Valkey) | Product Concrete Price | kv:price_product_concrete_merchant_relationship:de:1:1 |

{% endinfo_block %}

**Example Expected Data Fragment: Product Abstract Price**

```yaml
{
	"prices": {
		"2": {
			"EUR": {
				"priceData": null,
				"GROSS_MODE": {
					"DEFAULT": 9922
				},
				"NET_MODE": {
					"DEFAULT": 8922
				}
			},
			"CHF": {
				"priceData": null,
				"GROSS_MODE": {
						"DEFAULT": 11422
				},
				"NET_MODE": {
					"DEFAULT": 10322
				}
			}
		}
	}
}
```

**Example Expected Data Fragment: Product Concrete Price**

```yaml
{
"prices": {
		"2": {
			"EUR": {
				"priceData": null,
				"GROSS_MODE": {
					"DEFAULT": 12322
				},
				"NET_MODE": {
					"DEFAULT": 11222
				}
			},
			"CHF": {
				"priceData": null,
				"GROSS_MODE": {
					"DEFAULT": 10122
				},
				"NET_MODE": {
					"DEFAULT": 12522
				}
			}
		}
	}
}
```

#### Set up publishing

To publish all merchant relationship prices with `console publish:trigger-events`, register the following plugins:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| PriceProductAbstractMerchantRelationEventResourceBulkRepositoryPlugin | Allows publishing all `price_product_abstract_merchant_relationship` entries. | None | Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Event |
| PriceProductConcreteMerchantRelationEventResourceBulkRepositoryPlugin | Allows publishing all `price_product_concrete_merchant_relationship` entries. | None | Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Event |

**src/Pyz/Zed/EventBehavior/EventBehaviorDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\EventBehavior;

use Spryker\Zed\EventBehavior\EventBehaviorDependencyProvider as SprykerEventBehaviorDependencyProvider;
use Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Event\PriceProductAbstractMerchantRelationEventResourceBulkRepositoryPlugin;
use Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Event\PriceProductConcreteMerchantRelationEventResourceBulkRepositoryPlugin;

class EventBehaviorDependencyProvider extends SprykerEventBehaviorDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\EventBehavior\Dependency\Plugin\EventResourcePluginInterface>
     */
    protected function getEventTriggerResourcePlugins(): array
    {
        return [
            new PriceProductAbstractMerchantRelationEventResourceBulkRepositoryPlugin(),
            new PriceProductConcreteMerchantRelationEventResourceBulkRepositoryPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that `console publish:trigger-events --help` lists `price_product_abstract_merchant_relationship` and `price_product_concrete_merchant_relationship` as available resources.

{% endinfo_block %}

#### Add synchronization plugins

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| PriceProductAbstractMerchantRelationSynchronizationDataBulkPlugin | Can be executed to synchronize all `price_product_abstract_merchant_relationship` entries from the database to the key-value store (Redis or Valkey). | None | Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Synchronization |
| PriceProductConcreteMerchantRelationSynchronizationDataBulkPlugin | Can be executed to synchronize all `price_product_concrete_merchant_relationship` entries from the database to the key-value store (Redis or Valkey). | None | Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Synchronization |

**src/Pyz/Zed/Synchronization/SynchronizationDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Synchronization;

use Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Synchronization\PriceProductAbstractMerchantRelationSynchronizationDataBulkPlugin;
use Spryker\Zed\PriceProductMerchantRelationshipStorage\Communication\Plugin\Synchronization\PriceProductConcreteMerchantRelationSynchronizationDataBulkPlugin;
use Spryker\Zed\Synchronization\SynchronizationDependencyProvider as SprykerSynchronizationDependencyProvider;

class SynchronizationDependencyProvider extends SprykerSynchronizationDependencyProvider
{
	/**
	 * @return \Spryker\Zed\SynchronizationExtension\Dependency\Plugin\SynchronizationDataPluginInterface[]
	 */
	protected function getSynchronizationDataPlugins(): array
	{
		return [
			new PriceProductAbstractMerchantRelationSynchronizationDataBulkPlugin(),
			new PriceProductConcreteMerchantRelationSynchronizationDataBulkPlugin(),
		];
	}
}
```

{% info_block warningBox "Verification" %}

Verify if `console sync:data --help` has `price_product_abstract_merchant_relationship` and `price_product_concrete_merchant_relationship` as an available resource in the list.

{% endinfo_block %}

### 4) Import data

#### Import price product merchant relationships

Prepare your prices data according to your requirements using our demo data:

**vendor/spryker/price-product-merchant-relationship-data-import/data/import/price_product_merchant_relationship.csv**

```yaml
merchant_relation_key,abstract_sku,concrete_sku,price_type,store,currency,price_net,price_gross
mr-002,205,,DEFAULT,DE,EUR,9022,10022
mr-002,205,,DEFAULT,DE,CHF,11022,12522
mr-002,001,,DEFAULT,DE,EUR,8922,9922
mr-002,001,,DEFAULT,DE,CHF,10322,11422
mr-002,,001_25904006,DEFAULT,DE,EUR,11222,12322
mr-002,,001_25904006,DEFAULT,DE,CHF,12522,10122
mr-002,051,,DEFAULT,DE,EUR,11022,12322
mr-002,,051_29567823,DEFAULT,DE,EUR,10822,12022
mr-002,,051_30107816,DEFAULT,DE,EUR,11222,12222
mr-002,051,,DEFAULT,DE,CHF,12022,14022
mr-002,,051_29567823,DEFAULT,DE,CHF,12422,13822
mr-002,,051_30107816,DEFAULT,DE,CHF,12522,10322
mr-003,205,,DEFAULT,DE,EUR,9033,10033
mr-003,205,,DEFAULT,DE,CHF,11533,13033
mr-003,001,,DEFAULT,DE,EUR,8933,9933
mr-003,001,,DEFAULT,DE,CHF,10333,11433
mr-003,,001_25904006,DEFAULT,DE,EUR,11233,12333
mr-003,,001_25904006,DEFAULT,DE,CHF,12533,10133
mr-003,051,,DEFAULT,DE,EUR,11033,12333
mr-003,,051_29567823,DEFAULT,DE,EUR,10833,12033
mr-003,,051_30107816,DEFAULT,DE,EUR,11233,12233
mr-003,051,,DEFAULT,DE,CHF,12033,14033
mr-003,,051_29567823,DEFAULT,DE,CHF,12433,13833
mr-003,,051_30107816,DEFAULT,DE,CHF,12533,10333
```

| COLUMN | REQUIRED | DATA TYPE | DATA EXAMPLE | DATA EXPLANATION |
| --- | --- | --- | --- | --- |
|merchant_relation_key | ✓ | string | mr-001 | Unique identifier used to identify a merchant contract. |
| abstract_sku | mandatory (optional if `concrete_sku` provided) | string(unique) | 051 | Existing abstract product SKU to set the price for. |
| concrete_sku | mandatory (optional if `abstract_sku` provided) | string(unique) | 051_29567823 | Existing concrete product SKU to set the price for. |
| price_type | ✓ | string | DEFAULT | Name of the price type. By default it's 'DEFAULT', but could be project specific (strike, sale, ...). |
| store | ✓ | string | DE | Store name. |
| currency | ✓ | string | EUR | Currency ISO code. |
| price_net | optional | number | 100 | Net price in cents. |
| price_gross | optional | number | 120 | Gross price in cents. |

Register the following plugin to enable data import:

**src/Pyz/Zed/DataImport/DataImportDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataImport;

use Spryker\Zed\DataImport\DataImportDependencyProvider as SprykerDataImportDependencyProvider;
use Spryker\Zed\PriceProductMerchantRelationshipDataImport\Communication\Plugin\PriceProductMerchantRelationshipDataImportPlugin;

class DataImportDependencyProvider extends SprykerDataImportDependencyProvider
{
	/**
	 * @return array
	 */
	protected function getDataImporterPlugins(): array
	{
		return [
			new PriceProductMerchantRelationshipDataImportPlugin(),
		];
	}
}
```

Import data:

```bash
console data:import product-price-merchant-relationship
```

{% info_block warningBox "Verification" %}

Make sure that, in the database, the configured data has been added to the `spy_price_product_merchant_relationship` table.

{% endinfo_block %}

### 5) Set up behavior

#### Set up merchant relationship-related price handling

Enable the following behaviors by registering the plugins:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MerchantRelationshipPriceQueryCriteriaPlugin | Extends `PriceProduct` select prices SQL query for selecting prices from merchant relationship dimension if they are requested in `PriceProductCriteriaTransfer`→`priceDimension` or `PriceProductFilterTransfer`→`priceDimension` equals `PriceProductMerchantRelationshipConfig::PRICE_DIMENSION_MERCHANT_RELATIONSHIP` or `PriceProductFilterTransfer`→`priceDimension`→`idMerchantRelationship` is provided. | None | Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct |
| MerchantRelationshipPriceDimensionAbstractWriterPlugin | Enables saving product abstract prices to the `spy_price_product_merchant_relationship` table. | Requires `PriceProductTransfer.priceDimension.idMerchantRelationship`. | Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct |
| MerchantRelationshipPriceDimensionConcreteWriterPlugin | Enables saving product concrete prices to the `spy_price_product_merchant_relationship` table. | Requires `PriceProductTransfer.priceDimension.idMerchantRelationship`. | Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct |
| MerchantRelationshipPriceProductDimensionExpanderStrategyPlugin | Sets the type, the merchant relationship name, and the merchant status in a `PriceProductDimensionTransfer` that has `idMerchantRelationship`. | None | Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct |
| MerchantRelationshipPriceProductFilterPlugin | Filters out the prices of inactive merchants. If the price filter has `idMerchantRelationship`, also filters out the prices of other merchant relationships. Register it before the other price filter plugins, such as `PriceProductVolumeFilterPlugin`, so that they pick the minimum price only from the prices it keeps. | None | Spryker\Service\PriceProductMerchantRelationship\Plugin\PriceProduct |
| PriceProductMerchantRelationshipStorageDimensionPlugin | Adds MR prices to the list of available prices for the current customer when they are read from the key-value store (Redis or Valkey). | None | Spryker\Client\PriceProductMerchantRelationshipStorage\Plugin\PriceProductStorageExtension |
| MerchantRelationshipProductAbstractFormExpanderPlugin | Adds the **Merchant Price Dimension** drop-down to the **Price & Tax** tab of the abstract product edit page, so you can manage the prices of a specific merchant relationship. | None | Spryker\Zed\PriceProductMerchantRelationshipGui\Communication\Plugin\ProductManagement |
| MerchantRelationshipProductConcreteFormExpanderPlugin | Adds the **Merchant Price Dimension** drop-down to the **Price & Stock** tab of the product variant edit page, so you can manage the prices of a specific merchant relationship. | None | Spryker\Zed\PriceProductMerchantRelationshipGui\Communication\Plugin\ProductManagement |

**src/Pyz/Zed/ProductManagement/ProductManagementDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductManagement;

use Spryker\Zed\PriceProductMerchantRelationshipGui\Communication\Plugin\ProductManagement\MerchantRelationshipProductAbstractFormExpanderPlugin;
use Spryker\Zed\PriceProductMerchantRelationshipGui\Communication\Plugin\ProductManagement\MerchantRelationshipProductConcreteFormExpanderPlugin;
use Spryker\Zed\ProductManagement\ProductManagementDependencyProvider as SprykerProductManagementDependencyProvider;

class ProductManagementDependencyProvider extends SprykerProductManagementDependencyProvider
{
	/**
	 * @return \Spryker\Zed\ProductManagementExtension\Dependency\Plugin\ProductAbstractFormExpanderPluginInterface[]
	 */
	protected function getProductAbstractFormExpanderPlugins(): array
	{
		return [
			new MerchantRelationshipProductAbstractFormExpanderPlugin(),
		];
	}

	/**
	 * @return \Spryker\Zed\ProductManagementExtension\Dependency\Plugin\ProductConcreteFormExpanderPluginInterface[]
	 */
	protected function getProductConcreteFormExpanderPlugins(): array
	{
		return [
			new MerchantRelationshipProductConcreteFormExpanderPlugin(),
		];
	}
}
```

**src/Pyz/Zed/PriceProduct/PriceProductDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\PriceProduct;

use Spryker\Zed\PriceProduct\PriceProductDependencyProvider as SprykerPriceProductDependencyProvider;
use Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct\MerchantRelationshipPriceDimensionAbstractWriterPlugin;
use Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct\MerchantRelationshipPriceDimensionConcreteWriterPlugin;
use Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct\MerchantRelationshipPriceProductDimensionExpanderStrategyPlugin;
use Spryker\Zed\PriceProductMerchantRelationship\Communication\Plugin\PriceProduct\MerchantRelationshipPriceQueryCriteriaPlugin;

class PriceProductDependencyProvider extends SprykerPriceProductDependencyProvider
{
	/**
	 * @return \Spryker\Zed\PriceProductExtension\Dependency\Plugin\PriceDimensionQueryCriteriaPluginInterface[]
	 */
	protected function getPriceDimensionQueryCriteriaPlugins(): array
	{
		return array_merge(parent::getPriceDimensionQueryCriteriaPlugins(), [
			new MerchantRelationshipPriceQueryCriteriaPlugin(),
		]);
	}

	/**
	 * @return \Spryker\Zed\PriceProductExtension\Dependency\Plugin\PriceDimensionAbstractSaverPluginInterface[]
	 */
	protected function getPriceDimensionAbstractSaverPlugins(): array
	{
		return [
			new MerchantRelationshipPriceDimensionAbstractWriterPlugin(),
		];
	}

	/**
	 * @return \Spryker\Zed\PriceProductExtension\Dependency\Plugin\PriceDimensionConcreteSaverPluginInterface[]
	 */
	protected function getPriceDimensionConcreteSaverPlugins(): array
	{
		return [
			new MerchantRelationshipPriceDimensionConcreteWriterPlugin(),
		];
	}

	/**
	 * @return \Spryker\Service\PriceProductExtension\Dependency\Plugin\PriceProductDimensionExpanderStrategyPluginInterface[]
	 */
	protected function getPriceProductDimensionExpanderStrategyPlugins(): array
	{
		return [
			new MerchantRelationshipPriceProductDimensionExpanderStrategyPlugin(),
		];
	}
}
```

**src/Pyz/Service/PriceProduct/PriceProductDependencyProvider.php**

```php
<?php

namespace Pyz\Service\PriceProduct;

use Spryker\Service\PriceProduct\PriceProductDependencyProvider as SprykerPriceProductDependencyProvider;
use Spryker\Service\PriceProductMerchantRelationship\Plugin\PriceProduct\MerchantRelationshipPriceProductFilterPlugin;

class PriceProductDependencyProvider extends SprykerPriceProductDependencyProvider
{
	/**
	 * @return \Spryker\Service\PriceProductExtension\Dependency\Plugin\PriceProductFilterPluginInterface[]
	 */
	protected function getPriceProductDecisionPlugins(): array
	{
		return [
			// Register this plugin first: it removes the prices of inactive merchants, so the next filter plugins,
			// such as PriceProductVolumeFilterPlugin, pick the minimum price only from the prices of active merchants.
			new MerchantRelationshipPriceProductFilterPlugin(),
		];
	}
}
```

**src/Pyz/Client/PriceProductStorage/PriceProductStorageDependencyProvider.php**

```php
<?php

namespace Pyz\Client\PriceProductStorage;

use Spryker\Client\PriceProductMerchantRelationshipStorage\Plugin\PriceProductStorageExtension\PriceProductMerchantRelationshipStorageDimensionPlugin;
use Spryker\Client\PriceProductStorage\PriceProductStorageDependencyProvider as SprykerPriceProductStorageDependencyProvider;

class PriceProductStorageDependencyProvider extends SprykerPriceProductStorageDependencyProvider
{
	/**
	 * @return \Spryker\Client\PriceProductStorageExtension\Dependency\Plugin\PriceProductStoragePriceDimensionPluginInterface[]
	 */
	public function getPriceDimensionStorageReaderPlugins(): array
	{
		return [
			new PriceProductMerchantRelationshipStorageDimensionPlugin(),
		];
	}
}
```

{% info_block warningBox "Verification" %}

Make sure that the **Merchant Price Dimension** drop-down is displayed on the **Price & Tax** tab of the abstract product edit page and on the **Price & Stock** tab of the product variant edit page. When you select a merchant relationship, the page reloads and the prices table shows the prices of that merchant relationship, or an empty table if it has none. When you add or change prices for a merchant relationship and save the form, the prices are displayed after the page reloads, and the key-value store (Redis or Valkey) keys of this product are created or updated for the business units assigned to that merchant relationship.

{% endinfo_block %}

{% info_block warningBox "Verification" %}

Make sure that a logged in user, who belongs to a company business unit and that business unit is assigned to some Merchant Relationship with specified prices, sees Merchant Relationship prices on the Catalog and on the Product page.<br>Make sure that this user sees MIN price if their business unit is assigned to multiple Merchant Relationships with different prices for the same product.

{% endinfo_block %}

### Ensure compatibility

Check the following compatibility issues:

| PLUGIN | SPECIFICATION | NAMESPACE |
| --- | --- | --- |
| PriceFacetConfigTransferBuilderPlugin | This plugin displays price-range filter on the catalog page. It should be removed from plugin stack to avoid wrong displaying product with merchant prices. | Spryker\Client\CatalogPriceProductConnector\Plugin\ConfigTransferBuilder |

{% info_block warningBox "Verification" %}

Make sure that the price range filter is not displayed on the catalog page.

{% endinfo_block %}
