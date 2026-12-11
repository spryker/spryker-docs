---
title: Install the Back Office Glossary CSV Import and Export feature
description: Learn how to install the Back Office Glossary CSV Import and Export feature into your Spryker project.
last_updated: Dec 8, 2026
template: feature-integration-guide-template
---

The Back Office Glossary CSV Import and Export feature is the glossary data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature. The engine that stores jobs and runs, processes files, and provides the Back Office **Import & Export** pages is installed separately; this document installs the glossary plugin on top of it.

## Prerequisites

Install the required features:

| NAME | VERSION | REQUIRED |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | Required |
| Data Exchange Jobs | {{page.release_tag}} | Required |

For the Data Exchange Jobs feature, see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html).

## Install feature core

### 1) Install the required modules

```bash
composer require spryker/glossary:"^3.23.0" spryker/propel:"^3.24.0" --update-with-dependencies
```

The import steps of the job type persist keys and translations in batches through the `Propel` module, which is an optional dependency of `Glossary`: version 3.24.0 or later is required for the job type.

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| Glossary | vendor/spryker/glossary |
| Propel | vendor/spryker/propel |

{% endinfo_block %}

### 2) Set up transfer objects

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

### 3) Register the glossary schema plugin

The engine learns about the *glossary-csv-import* job type from the schema plugin registered in the `DataExchange` dependency provider. The registration in `getImportSchemaPlugins()` adds the type to the **Type** field of the job form. The registration in `getExportSchemaPlugins()` makes its jobs exportable; for a type without it, the export fails with `No export schema plugin found for job type "glossary-csv-import".`

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| GlossaryCsvSchemaPlugin | Provides the *glossary-csv-import* job type: its column schema with one translation column per locale, the import steps, the export step, and the placeholder values. One row per glossary key. | None | Spryker\Zed\Glossary\Communication\Plugin\DataExchange |

</div>

**src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Spryker\Zed\DataExchange\DataExchangeDependencyProvider as SprykerDataExchangeDependencyProvider;
use Spryker\Zed\Glossary\Communication\Plugin\DataExchange\GlossaryCsvSchemaPlugin;

class DataExchangeDependencyProvider extends SprykerDataExchangeDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface>
     */
    protected function getImportSchemaPlugins(): array
    {
        return [
            new GlossaryCsvSchemaPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportSchemaPluginInterface>
     */
    protected function getExportSchemaPlugins(): array
    {
        return [
            new GlossaryCsvSchemaPlugin(),
        ];
    }
}
```

To ship an import job of the new type with the project, add a row with the `glossary-csv-import` type to `data/import/common/common/import_job.csv` and run `console data:import:import-job`. See [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#import-data).

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and click **Create Import Job**. Make sure that **glossary-csv-import** is offered in the **Type** field.

Create a job with the *glossary-csv-import* type, download its template, and make sure that the header row contains the *Code* column and one *Translation (…)* column per locale of the shop.

Import a CSV file with one row that has a new key and translations in two locales, and verify the following:

- The key is created and the translations appear under **Administration&nbsp;> Glossary** and, after Publish and Synchronize, on the Storefront.
- A second import of the row with a changed translation in one locale and an empty cell in the other updates the first translation and removes the second one from the Storefront after Publish and Synchronize.
- A row whose key is written in another case than the stored key is reported as an error that names the stored spelling.

{% endinfo_block %}
