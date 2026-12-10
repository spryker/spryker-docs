

## Install feature core

### Prerequisites

Install the required features:

| NAME | VERSION |
| --- | --- |
| Spryker Core | {{page.release_tag}} |
| Product Lists | {{page.release_tag}} |
| Merchant | {{page.release_tag}} |

### 1) Install the required modules

Install the required modules using Composer:

```bash
composer require spryker-feature/merchant-product-restrictions:"{{page.release_tag}}" --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| MerchantRelationshipProductList | vendor/spryker/merchant-relationship-product-list |
| MerchantRelationshipProductListDataImport | `vendor/spryker/merchant-relationship-product-list-data-import |
| MerchantRelationshipProductListGui | vendor/spryker/merchant-relationship-product-list-gui |

{% endinfo_block %}

### 2) Set up database schema

Run the following commands to apply database changes, as well as generate entity and transfer changes:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied in the database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_product_list.fk_merchant_relationship | column | created |

{% endinfo_block %}

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied in transfer objects:

| TRANSFER | TYPE | EVENT | TYPE |
| --- | --- | --- | --- |
| MerchantRelationshipFilter | class | created | src/Generated/Shared/Transfer/MerchantRelationshipFilterTransfer |

{% endinfo_block %}


### 3) Import data

#### Import merchant relationship to product lists

Prepare your data according to your requirements using our demo data:

```yaml
merchant_relation_key,product_list_key
mr-008,pl-001
mr-008,pl-002
mr-008,pl-003
mr-009,pl-004
mr-010,pl-005
mr-011,pl-006
mr-011,pl-007
mr-011,pl-008
```

| COLUMN | REQUIRED | DATA TYPE | DATA EXAMPLE | DATA EXPLANATION |
| --- | --- | --- | --- | --- |
|merchant_relation_key  | ✓ | string | mr-008 | Identifier of merchant relations. The merchant relations must exist already. |
| product_list_key |mandatory  | string | pl-001 | Identifier of product lists. The product lists must exist already. |

Register the following plugin to enable data import:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MerchantRelationshipProductListDataImportPlugin | Imports basic product list data into the database. | <ul><li>Merchant relations must be imported first.</li><li>Product lists must be imported first.</li></ul> | Spryker\Zed\MerchantRelationshipProductListDataImport\Communication\Plugin |

**src/Pyz/Zed/DataImport/DataImportDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataImport;

use Spryker\Zed\DataImport\DataImportDependencyProvider as SprykerDataImportDependencyProvider;
use Spryker\Zed\MerchantRelationshipProductListDataImport\Communication\Plugin\MerchantRelationshipProductListDataImportPlugin;

class DataImportDependencyProvider extends SprykerDataImportDependencyProvider
{
    /**
     * @return array
     */
    protected function getDataImporterPlugins(): array
    {
        return [
            new MerchantRelationshipProductListDataImportPlugin(),
        ];
    }
}
```

Import data:

```bash
console data:import merchant-relationship-product-list
```

{% info_block warningBox "Verification" %}

Make sure that the configured data are added to the `spy_product_list` table in the database.

{% endinfo_block %}

### 4) Set up behavior

#### Expand the customer with the product lists of their merchant relationships

A logged-in customer sees products according to the product lists on their customer transfer. There are two ways to add the product lists of merchant relationships to it. Use the plugin stack for a new project, and for a project that also assigns product lists to customer groups.

##### Recommended: Use the customer product list collection stack

The `ProductList` module builds the product list collection of a customer from a stack of plugins, one per source of product lists. Merchant relationships are one source, and customer groups of the [B2B Customer Groups feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-b2b-customer-groups-feature.html#install-product-lists-per-customer-group) are another. This way requires `spryker/product-list-extension` 1.2.0 or later.

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ProductListCollectionCustomerTransferExpanderPlugin | Starts an empty product list collection on the customer, runs the `CustomerProductListCollectionExpanderPluginInterface` stack, and removes duplicate product list IDs. | Registered after the plugins that expand the customer with its company user. | Spryker\Zed\ProductList\Communication\Plugin\Customer |
| MerchantRelationshipCustomerProductListCollectionExpanderPlugin | Adds the product lists of the merchant relationships of the business unit of the customer's company user. | `ProductListCollectionCustomerTransferExpanderPlugin` is registered. | Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\ProductList |

**src/Pyz/Zed/Customer/CustomerDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Customer;

use Spryker\Zed\BusinessOnBehalf\Communication\Plugin\Customer\DefaultCompanyUserCustomerTransferExpanderPlugin;
use Spryker\Zed\CompanyUser\Communication\Plugin\Customer\CustomerTransferCompanyUserExpanderPlugin;
use Spryker\Zed\Customer\CustomerDependencyProvider as SprykerCustomerDependencyProvider;
use Spryker\Zed\ProductList\Communication\Plugin\Customer\ProductListCollectionCustomerTransferExpanderPlugin;

class CustomerDependencyProvider extends SprykerCustomerDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\Customer\Dependency\Plugin\CustomerTransferExpanderPluginInterface>
     */
    protected function getCustomerTransferExpanderPlugins(): array
    {
        return [
            new CustomerTransferCompanyUserExpanderPlugin(),
            new DefaultCompanyUserCustomerTransferExpanderPlugin(),
            new ProductListCollectionCustomerTransferExpanderPlugin(),
        ];
    }
}
```

**src/Pyz/Zed/ProductList/ProductListDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductList;

use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\ProductList\MerchantRelationshipCustomerProductListCollectionExpanderPlugin;
use Spryker\Zed\ProductList\ProductListDependencyProvider as SprykerProductListDependencyProvider;

class ProductListDependencyProvider extends SprykerProductListDependencyProvider
{
    /**
     * @return list<\Spryker\Zed\ProductListExtension\Dependency\Plugin\CustomerProductListCollectionExpanderPluginInterface>
     */
    protected function getCustomerProductListCollectionExpanderPlugins(): array
    {
        return [
            new MerchantRelationshipCustomerProductListCollectionExpanderPlugin(),
        ];
    }
}
```

`ProductListCollectionCustomerTransferExpanderPlugin` replaces the product list collection that is already on the customer transfer. If your project sets product list IDs on the customer transfer in another place, move that code into a plugin that implements `CustomerProductListCollectionExpanderPluginInterface` and register it in the stack. Otherwise, those IDs are dropped.

##### Deprecated: Expand the customer with a single plugin

Projects that installed this feature before the plugin stack existed register the following plugin. It is deprecated and still works, but it adds only the product lists of merchant relationships. To switch to the stack, replace it with `ProductListCollectionCustomerTransferExpanderPlugin` at the same position and register `MerchantRelationshipCustomerProductListCollectionExpanderPlugin` as described above. Do not register both customer plugins.

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ProductListCustomerTransferExpanderPlugin | Expands the customer transfer with the product lists of the merchant relationships of the business unit of the customer's company user. Deprecated: use `ProductListCollectionCustomerTransferExpanderPlugin` and `MerchantRelationshipCustomerProductListCollectionExpanderPlugin` instead. | None | Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\Customer |

**src/Pyz/Zed/Customer/CustomerDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Customer;

use Spryker\Zed\Customer\CustomerDependencyProvider as SprykerCustomerDependencyProvider;
use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\Customer\ProductListCustomerTransferExpanderPlugin;

class CustomerDependencyProvider extends SprykerCustomerDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\Customer\Dependency\Plugin\CustomerTransferExpanderPluginInterface>
     */
    protected function getCustomerTransferExpanderPlugins(): array
    {
        return [
            new ProductListCustomerTransferExpanderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that a customer whose merchant relationship has product lists assigned sees products only according to these product lists after logging in.

{% endinfo_block %}

#### Register post-create and post-update plugins for MerchantRelationship module

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
|ProductListMerchantRelationshipPostCreatePlugin | Assigns Product Lists to Merchant Relationship after its creation. | None |  Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\MerchantRelationship |
|ProductListMerchantRelationshipPostUpdatePlugin | Assigns/unassigns Product Lists to Merchant Relationship after its update. | None |  Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\MerchantRelationship |
|ProductListRelationshipMerchantRelationshipPreDeletePlugin  | Cleanups relations to merchant from product list on merchant relationship removing. | None |  Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\MerchantRelationship |

**src/Pyz/Zed/MerchantRelationship/MerchantRelationshipDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\MerchantRelationship;

use Spryker\Zed\MerchantRelationship\MerchantRelationshipDependencyProvider as SprykerMerchantRelationshipDependencyProvider;
use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\MerchantRelationship\ProductListMerchantRelationshipPostCreatePlugin;
use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\MerchantRelationship\ProductListMerchantRelationshipPostUpdatePlugin;
use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\MerchantRelationship\ProductListRelationshipMerchantRelationshipPreDeletePlugin;

class MerchantRelationshipDependencyProvider extends SprykerMerchantRelationshipDependencyProvider
{
    /**
     * @return \Spryker\Zed\MerchantRelationshipExtension\Dependency\Plugin\MerchantRelationshipPreDeletePluginInterface[]
     */
    protected function getMerchantRelationshipPreDeletePlugins(): array
    {
        return [
            new ProductListRelationshipMerchantRelationshipPreDeletePlugin(),
        ];
    }
    /**
     * @return \Spryker\Zed\MerchantRelationshipExtension\Dependency\Plugin\MerchantRelationshipPostCreatePluginInterface[]
     */
    protected function getMerchantRelationshipPostCreatePlugins(): array
    {
        return [
            new ProductListMerchantRelationshipPostCreatePlugin(),
        ];
    }

    /**
     * @return \Spryker\Zed\MerchantRelationshipExtension\Dependency\Plugin\MerchantRelationshipPostUpdatePluginInterface[]
     */
    protected function getMerchantRelationshipPostUpdatePlugins(): array
    {
        return [
            new ProductListMerchantRelationshipPostUpdatePlugin(),
        ];
    }
}
```

{% info_block warningBox "your title goes here" %}

Make sure that `fk_merchant_relationship field` of the `spy_product_list` table was changed while assigning product lists at merchant relationship create/update pages.

Make sure that `fk_merchant_relationship` field of the `spy_product_list` will be set to null after merchant relationship deletion.

{% endinfo_block %}

#### Register delete pre-check plugins for the ProductList module

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MerchantRelationshipProductListDeletePreCheckPlugin | Finds merchant relationships that use given Product List. Disallows Product List deleting if any usage cases found. | None | Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\ProductList |

**src/Pyz/Zed/ProductList/ProductListDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductList;

use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\ProductList\MerchantRelationshipProductListDeletePreCheckPlugin;
use Spryker\Zed\ProductList\ProductListDependencyProvider as SprykerProductListDependencyProvider;

class ProductListDependencyProvider extends SprykerProductListDependencyProvider
{
    /**
     * @return \Spryker\Zed\ProductListExtension\Dependency\Plugin\ProductListDeletePreCheckPluginInterface[]
     */
    protected function getProductListDeletePreCheckPlugins(): array
    {
        return [
            new MerchantRelationshipProductListDeletePreCheckPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that it's impossible to delete a Product List if it's used by Merchant Relation.

{% endinfo_block %}

### 8) Configure Zed UI

#### Register Form Expander Plugins for the MerchantRelationshipGui module

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ProductListMerchantRelationshipCreateFormExpanderPlugin | Adds Product List multi-select field to merchant relationship create form. | None | Spryker\Zed\MerchantRelationshipProductListGui\Communication\Plugin\MerchantRelationshipGui |
| ProductListMerchantRelationshipEditFormExpanderPlugin | Adds Product List multi-select field to merchant relationship create form. | None | Spryker\Zed\MerchantRelationshipProductListGui\Communication\Plugin\MerchantRelationshipGui |
|   |   |   |   |

{% info_block warningBox "Verification" %}

Make sure that additional field **Assigned Product Lists** is present at **Merchant Relationship create/edit** pages.

{% endinfo_block %}

#### Register plugins for the ProductListGui module

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MerchantRelationListProductListTopButtonsExpanderPlugin | Expands buttons list with Merchant Relations list page button. |  | Spryker\Zed\MerchantRelationshipProductListGui\Communication\Plugin\ProductListGui|
| MerchantRelationshipProductListUsedByTableExpanderPlugin | Expands table data with Merchant Relationships which use Product List. |  | Spryker\Zed\MerchantRelationshipProductListGui\Communication\Plugin\ProductListGui |

**src/Pyz/Zed/ProductListGui/ProductListGuiDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductListGui;

use Spryker\Zed\MerchantRelationshipProductListGui\Communication\Plugin\ProductListGui\MerchantRelationListProductListTopButtonsExpanderPlugin;
use Spryker\Zed\MerchantRelationshipProductListGui\Communication\Plugin\ProductListGui\MerchantRelationshipProductListUsedByTableExpanderPlugin;
use Spryker\Zed\ProductListGui\ProductListGuiDependencyProvider as SprykerProductListGuiDependencyProvider;

class ProductListGuiDependencyProvider extends SprykerProductListGuiDependencyProvider
{
    /**
     * @return \Spryker\Zed\ProductListGuiExtension\Dependency\Plugin\ProductListTopButtonsExpanderPluginInterface[]
     */
    protected function getProductListTopButtonsExpanderPlugins(): array
    {
        return [
            new MerchantRelationListProductListTopButtonsExpanderPlugin(),
        ];
    }

    /**
     * @return \Spryker\Zed\ProductListGuiExtension\Dependency\Plugin\ProductListUsedByTableExpanderPluginInterface[]
     */
    protected function getProductListUsedByTableExpanderPlugins(): array
    {
        return [
            new MerchantRelationshipProductListUsedByTableExpanderPlugin(),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Make sure that **Merchant Relations** button exists on the **Overview of Product lists** page.

Make sure that **Used by** table was populated by merchant relationships (in cases of relationship) on the **Edit Product List** page.

{% endinfo_block %}
