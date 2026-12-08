---
title: Install the Back Office Product CSV Import and Export feature
description: Learn how to install the Back Office Product CSV Import and Export feature into your Spryker project.
last_updated: Dec 8, 2026
template: feature-integration-guide-template
redirect_from:
  - /docs/pbc/all/product-experience-management/latest/install-the-product-experience-management-feature.html
  - /docs/pbc/all/product-experience-management/latest/install-the-product-experience-management-feature
---

The Back Office Product CSV Import and Export feature is the product data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature. The engine that stores jobs and runs, processes files, and provides the Back Office **Import & Export** pages is installed separately; this document installs the product plugin on top of it.

## Prerequisites

Install the required features:

| NAME | VERSION | REQUIRED |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | Required |
| Data Exchange Jobs | {{page.release_tag}} | Required |
| Product | {{page.release_tag}} | Required |
| Product Image | {{page.release_tag}} | Required |
| Price Product | {{page.release_tag}} | Required |
| Stock | {{page.release_tag}} | Required |
| Tax | {{page.release_tag}} | Required |
| Store | {{page.release_tag}} | Required |
| Locale | {{page.release_tag}} | Required |
| Category | {{page.release_tag}} | Required |
| Merchant | {{page.release_tag}} | Required |
| Product Approval Process | {{page.release_tag}} | Required |
| Shipment Type | {{page.release_tag}} | Required |

For the Data Exchange Jobs feature, see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html).

## Install feature core

### 1) Install the required modules

```bash
composer require spryker-feature/product-experience-management:"{{page.release_tag}}" --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| ProductExperienceManagement | vendor/spryker-feature/product-experience-management |

{% endinfo_block %}

### 2) Set up configuration

The product plugin reads the *Approval Status* column of abstract product rows and the *Product Status* column of concrete product rows, and relies on `spryker/product-approval` for the approval statuses of abstract products. The following settings are defined in `SprykerFeature\Zed\ProductExperienceManagement\ProductExperienceManagementConfig`:

| SETTING | DESCRIPTION |
| --- | --- |
| `getProductConcreteStatuses()` | Statuses accepted in the *Product Status* column of concrete product rows. Rows with any other value are skipped and reported as errors. |
| `getProductConcreteStatusActive()` | Status that activates a concrete product. Every other status from `getProductConcreteStatuses()` deactivates it. |
| `getPriceRoundUpFromDigit()` | The first dropped fraction digit from which an imported decimal price is rounded up. Default: `5` (`PRICE_ROUND_UP_FROM_DIGIT`), which rounds half up: for a currency with two fraction digits, `1.334` is imported as `1.33` and `1.335` as `1.34`. Only the first dropped digit is compared: `1` rounds up whenever the first dropped digit is not `0`, so `1.3301` stays `1.33`; `10` disables rounding, so the extra digits are cut off. A value below `1` rounds up every decimal amount, also an exact one: with `0`, `1.33` is imported as `1.34`. Use a value from `1` to `10`. See [Price format](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html#price-format). |

To change the defaults, extend the module configuration on the project level:

**src/Pyz/Zed/ProductExperienceManagement/ProductExperienceManagementConfig.php**

```php
<?php

namespace Pyz\Zed\ProductExperienceManagement;

use SprykerFeature\Zed\ProductExperienceManagement\ProductExperienceManagementConfig as SprykerProductExperienceManagementConfig;

class ProductExperienceManagementConfig extends SprykerProductExperienceManagementConfig
{
    /**
     * @return list<string>
     */
    public function getProductConcreteStatuses(): array
    {
        return ['active', 'inactive'];
    }

    public function getProductConcreteStatusActive(): string
    {
        return 'active';
    }

    public function getPriceRoundUpFromDigit(): int
    {
        return 5;
    }
}
```

The engine settings, such as the batch size, the maximum upload size, and the number of errors shown inline, are defined in `DataExchangeConfig`; see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#2-set-up-configuration).

### 3) Set up transfer objects

Generate the transfer objects of the product plugin:

```bash
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes in transfer objects have been applied:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| ImportRowValidationCollection | class | created | src/Generated/Shared/Transfer/ImportRowValidationCollectionTransfer |

{% endinfo_block %}

### 4) Register the product schema plugins

The engine learns about the *products-csv-import* and *simple-product-csv-import* job types from the schema plugins registered in the `DataExchange` dependency provider. Without this registration, the types are not offered when creating an import job. Register only the types your project needs. The module also ships the category data type; see [Install the Back Office Category CSV Import and Export feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-category-csv-import-and-export-feature.html).

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ProductCsvSchemaPlugin | Provides the *products-csv-import* job type: its column schema, import steps, export steps, and placeholder values. One row per abstract or concrete product. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange |
| SimpleProductCsvSchemaPlugin | Provides the *simple-product-csv-import* job type: one row per product, imported as the abstract product and its concrete product with the same steps. The export contains only products with exactly one concrete product. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange |

</div>

**src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Spryker\Zed\DataExchange\DataExchangeDependencyProvider as SprykerDataExchangeDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange\ProductCsvSchemaPlugin;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange\SimpleProductCsvSchemaPlugin;

class DataExchangeDependencyProvider extends SprykerDataExchangeDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface>
     */
    protected function getImportSchemaPlugins(): array
    {
        return [
            new ProductCsvSchemaPlugin(),
            new SimpleProductCsvSchemaPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportSchemaPluginInterface>
     */
    protected function getExportSchemaPlugins(): array
    {
        return [
            new ProductCsvSchemaPlugin(),
            new SimpleProductCsvSchemaPlugin(),
        ];
    }
}
```

To ship a job per type with the project, add the jobs to `data/import/common/common/import_job.csv` with the configuration `{"prices":{"price_format":"."}}`; see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#5-import-data). A job seeded without a price format reads prices in cents.

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and click **Create Import Job**. Make sure that **products-csv-import** and **simple-product-csv-import** are offered in the **Type** field.

Create a job with the *products-csv-import* type. Make sure that the **Options** tab shows the **Prices&nbsp;> Price format** option with *Decimal point* selected. Download the template of the job and make sure that the header row contains the product columns, for example *Abstract SKU*, *Concrete SKU*, *Approval Status*, *Product Status*, and one *Name (…)* column per locale.

Import a CSV file with a concrete product row and verify the following:

- A row with the status returned by `getProductConcreteStatusActive()` activates the concrete product.
- A row with a status that is not in `getProductConcreteStatuses()` is skipped and reported as an error.

Create a job with the *simple-product-csv-import* type, download its template, and make sure that the header row contains the *Approval Status* and *Product Status* columns. Import a CSV file with one row that has *Abstract SKU* and *Concrete SKU* filled in, and verify that the abstract product and the concrete product are created from that row.

{% endinfo_block %}

### 5) Generate Back Office translations

The module ships the Back Office translations of the price format option: *Prices*, *Price format*, *Decimal point*, *Decimal comma*, *Cents, no separator*, the step description *How prices are written in the CSV files this job receives.*, and the examples `e.g. 1250.50`, `e.g. 1250,50`, and `e.g. 125050`. Generate the translation cache to load them:

```bash
console translator:generate-cache
```

{% info_block warningBox "Verification" %}

Switch the Back Office to German, create an import job with the *products-csv-import* type, and make sure that the **Options** tab shows the translated labels, for example *Dezimalpunkt*.

{% endinfo_block %}
