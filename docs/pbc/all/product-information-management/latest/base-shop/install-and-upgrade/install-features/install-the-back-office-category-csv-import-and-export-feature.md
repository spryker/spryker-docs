---
title: Install the Back Office Category CSV Import and Export feature
description: Learn how to install the Back Office Category CSV Import and Export feature into your Spryker project.
last_updated: Dec 8, 2026
template: feature-integration-guide-template
---

The Back Office Category CSV Import and Export feature is the category data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature. The engine that stores jobs and runs, processes files, and provides the Back Office **Import & Export** pages is installed separately; this document installs the category plugin on top of it. The plugin ships with the `ProductExperienceManagement` module together with the product CSV job types; see [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html).

## Prerequisites

Install the required features:

| NAME | VERSION | REQUIRED |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | Required |
| Data Exchange Jobs | {{page.release_tag}} | Required |
| Category Management | {{page.release_tag}} | Required |
| Category Image | {{page.release_tag}} | Required |

For the Data Exchange Jobs feature, see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html). The category plugin writes the category tables directly, so no plugin of the category form is needed for it; the tables, the Back Office pages, and the image export come from [Install the Category Management feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-category-management-feature.html) and [Install the Category Image feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-category-image-feature.html).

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

The URLs the import generates for a category take their locale prefix from `ProductExperienceManagementConfig::isFullLocaleNamesInCategoryUrlEnabled()`, which mirrors `CategoryConfig::isFullLocaleNamesInUrlEnabled()` of the Back Office. The default is `false`, the prefix is the language code, for example `/de/`. If your project returns `true` from the `Category` method, return `true` from the `ProductExperienceManagement` method as well, so that the import and the Back Office generate the same URLs:

**src/Pyz/Zed/ProductExperienceManagement/ProductExperienceManagementConfig.php**

```php
<?php

namespace Pyz\Zed\ProductExperienceManagement;

use SprykerFeature\Zed\ProductExperienceManagement\ProductExperienceManagementConfig as SprykerFeatureProductExperienceManagementConfig;

class ProductExperienceManagementConfig extends SprykerFeatureProductExperienceManagementConfig
{
    public function isFullLocaleNamesInCategoryUrlEnabled(): bool
    {
        return true;
    }
}
```

### 3) Set up transfer objects

Generate the transfer objects:

```bash
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following transfer objects exist:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| ImportStepRequest | class | created | src/Generated/Shared/Transfer/ImportStepRequestTransfer |
| ImportStepResponse | class | created | src/Generated/Shared/Transfer/ImportStepResponseTransfer |
| ImportStepError | class | created | src/Generated/Shared/Transfer/ImportStepErrorTransfer |
| ImportPublishEvent | class | created | src/Generated/Shared/Transfer/ImportPublishEventTransfer |

{% endinfo_block %}

### 4) Register the category schema plugin

The engine learns about the *category-csv-import* job type from the schema plugin registered in the `DataExchange` dependency provider. The registration in `getImportSchemaPlugins()` adds the type to the **Type** field of the job form. The registration in `getExportSchemaPlugins()` makes its jobs exportable; for a type without it, the export fails with `No export schema plugin found for job type "category-csv-import".` Add the plugin next to the product schema plugins when the project uses them.

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CategoryCsvSchemaPlugin | Provides the *category-csv-import* job type: its column schema with one column per locale for the names and meta data and one column group per locale and image number for the images, the import steps, the export steps, and the placeholder values. One row per category. | None | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange |

</div>

**src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Spryker\Zed\DataExchange\DataExchangeDependencyProvider as SprykerDataExchangeDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange\CategoryCsvSchemaPlugin;

class DataExchangeDependencyProvider extends SprykerDataExchangeDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface>
     */
    protected function getImportSchemaPlugins(): array
    {
        return [
            new CategoryCsvSchemaPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportSchemaPluginInterface>
     */
    protected function getExportSchemaPlugins(): array
    {
        return [
            new CategoryCsvSchemaPlugin(),
        ];
    }
}
```

To ship an import job of the new type with the project, add a row with the `category-csv-import` type to `data/import/common/common/import_job.csv` and run `console data:import:import-job`. See [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#import-data).

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and click **Create Import Job**. Make sure that **category-csv-import** is offered in the **Type** field.

Create a job with the *category-csv-import* type, download its template, and make sure that the header row contains *Category Code*, *Parent Category Code*, *Additional Parent Category Codes*, *Stores*, *Template*, the flag columns, *Sort Order*, one *Name (…)* column per locale, and the *Image Small (…)* and *Image Large (…)* columns per locale and per image number, including the `Default` locale.

Import a CSV file with a parent row and a child row that names the parent, with the root category of the shop as the parent of the first row, and verify the following:

- Both categories appear under **Catalog&nbsp;> Category** with the stores, names, and images of the file.
- A second import with only the *Category Code* and *Name (…)* columns and a changed name updates the name and keeps every other value.
- A new category with an empty *Parent Category Code* is reported as an error that names the existing root category.

{% endinfo_block %}
