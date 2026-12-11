---
title: Upgrade the ProductExperienceManagement module
description: Learn how to upgrade the ProductExperienceManagement module to the version with a separate Approval Status column in the product CSV, and to the version that moves the Back Office CSV import and export engine to the DataExchange module.
last_updated: Nov 17, 2026
template: module-migration-guide-template
---

## Upgrade from version 5.* to version 6.0.0

*Estimated migration time: 1 hour*

Up to version 5.*, the product CSV of the *products-csv-import* job type had one status column, *Product Status*, with a meaning that depended on the row type: the approval status (`draft`, `waiting_for_approval`, `approved`, `denied`) in an abstract product row, the active state (`active`, `inactive`) in a concrete product row. From version 6.0.0, the schema has a separate *Approval Status* column after *Concrete SKU*: an abstract product row carries its approval status there, and *Product Status* is the status of the concrete product only. The export writes the approval status of an abstract product into *Approval Status*. The new *simple-product-csv-import* job type, where one row describes both products, uses the same two columns; see [Back Office product CSV import and export feature overview](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html#product-statuses).

Version 6.0.0 also renames the product schema plugin, moves and renames the import and export classes, requires `spryker/data-exchange-extension` 1.0.0, makes *Abstract SKU* required, and changes how prices are read. To upgrade, follow the steps below.

### 1) Update the modules

```bash
composer require spryker-feature/product-experience-management:"^6.0.0" spryker/data-exchange:"^0.8.0" spryker/data-exchange-extension:"^1.0.0" --update-with-dependencies
```

The new version of `spryker/data-exchange` adds the `configuration` column of `spy_import_job`, new transfer objects, and the **Options** tab of the job form. Regenerate the code and build the Back Office frontend:

```bash
console transfer:generate
console propel:install
console translator:generate-cache
console frontend:zed:build
```

### 2) Update the plugin registration

`Communication\Plugin\ProductCsvImportSchemaPlugin` was renamed to `Communication\Plugin\DataExchange\ProductCsvSchemaPlugin`. Replace the import and the registrations in `getImportSchemaPlugins()` and `getExportSchemaPlugins()` of `src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php`:

```php
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange\ProductCsvSchemaPlugin;
```

To offer the new *simple-product-csv-import* type as well, register `SimpleProductCsvSchemaPlugin` from the same namespace in both stacks; see [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html).

### 3) Update the import files

Add the *Approval Status* column to the CSV files of the *products-csv-import* type and move the value of every abstract product row from *Product Status* to *Approval Status*; leave *Product Status* empty in abstract product rows and *Approval Status* empty in concrete product rows:

Before 6.0.0:

| ABSTRACT SKU | CONCRETE SKU | PRODUCT STATUS |
| --- | --- | --- |
| 001 |  | approved |
| 001 | 001_25904006 | active |

From 6.0.0:

| ABSTRACT SKU | CONCRETE SKU | APPROVAL STATUS | PRODUCT STATUS |
| --- | --- | --- | --- |
| 001 |  | approved |  |
| 001 | 001_25904006 |  | active |

A file in the old format is rejected row by row: every abstract product row is reported with an empty *Approval Status*, and the concrete product rows that follow it in the same batch are reported with `Abstract product '001' is not imported because its row 2 has errors. Fix that row and try again.`

Check the files for the following rules that changed in 6.0.0 as well:

- *Abstract SKU* is required: a file without the column is rejected, and a concrete product row with an empty *Abstract SKU* is rejected. Up to 5.*, the concrete SKU was used as the abstract SKU in that case.
- A filled *Stores* cell is the full list of stores of the abstract product: the stores it does not list are unassigned.
- A URL that another product already has, in the shop or in an earlier row of the file, rejects the row.

Existing jobs need no change: the import, the template, and the export use the current schema of the plugin. Also update the import files of end-to-end tests that import products through the Back Office.

### 4) Check the price format of the jobs

Up to 5.*, a price cell was cast to an integer in cents, so `12.99` was imported as 12 cents. From 6.0.0, every product import job has the **Prices&nbsp;> Price format** option, set in the **Options** tab when the job is created. A job created before 6.0.0 has no price format and reads prices in cents, digits only: a value with a separator, such as `12.99`, rejects the row. To import prices with a decimal separator, create a new job with the *Decimal point* or *Decimal comma* format, or seed it with the configuration `{"prices":{"price_format":"."}}`; see [Price format](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html#price-format).

### 5) Update custom import steps, export steps, and overrides

If a project step extends `AbstractProductCsvImportStep`, extend `SprykerFeature\Zed\ProductExperienceManagement\Business\DataImport\ImportStep\Product\AbstractProductImportStep` instead. Read the approval status of an abstract product row with `getApprovalStatus()` and the status of a concrete product with `getProductStatus()`; both return the lowercased value. The `DataExchangeExtension` 1.0.0 interfaces pass request transfers instead of arrays: implement `executeBatch(ImportStepRequestTransfer $importStepRequestTransfer)` and read the rows with `getRows()`, the headers with `getPropertyNamesInFile()`, and the job type with `getImportType()`. Custom export steps implement `exportRows(ExportStepRequestTransfer $exportStepRequestTransfer)`, and export data providers implement `getBatch(ExportDataProviderRequestTransfer $exportDataProviderRequestTransfer)`.

The import and export classes moved from `Business\ImportStep\ProductCsvImport\*` and `Business\ExportStep\ProductCsv\*` to `Business\DataImport\*` and `Business\DataExport\*`, and the factory methods were renamed: `createProductCsvImportSteps()` to `createProductImportSteps()`, `createProductCsvExportSteps()` to `createProductExportSteps()`, and `createProductCsvExportDataProvider()` to `createProductExportDataProvider()`. A project override of an old method name is ignored without an error, so rename it. `ProductExperienceManagementDependencyProvider::FACADE_CATEGORY` was removed; remove project code that references it.

{% info_block warningBox "Verification" %}

Log in to the Back Office and verify the following:

- **Import & Export&nbsp;> Import&nbsp;> Create Import Job** offers **products-csv-import** as a type, and the **Options** tab of the form shows **Price format**.
- The template of a *products-csv-import* job, downloaded from **Import & Export&nbsp;> Import**, contains the *Approval Status* column after *Concrete SKU*.
- A file with an abstract product row that has `approved` in *Approval Status* and an empty *Product Status* is imported without errors.
- An export of the job fills *Approval Status* in the abstract product rows and *Product Status* in the concrete product rows.

{% endinfo_block %}

## Upgrade from version 4.0.* to version 5.0.0

*Estimated migration time: 1 hour*

Up to version 4.0.*, the `ProductExperienceManagement` module contained both the product CSV import and the engine that runs any CSV import: the `spy_import_job*` tables, the Back Office *Import & Export* pages, the `import:job:run` console command, and the plugin interfaces for import steps. From version 5.0.0, the engine lives in the new `spryker/data-exchange` module and the plugin interfaces in `spryker/data-exchange-extension`; together they form the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature. `ProductExperienceManagement` keeps only the product plugin: `ProductCsvImportSchemaPlugin`, the product import and export steps, and `ProductCsvExportPlaceholderProvider`.

The database tables, the transfer objects, the console command name, and the Back Office menu are unchanged. The following table lists what moved and what the project has to adjust.

<div class="width-100">

| BEFORE 5.0.0 | FROM 5.0.0 |
| --- | --- |
| `SprykerFeature\Zed\ProductExperienceManagement\Business\Dependency\Plugin\*` interfaces | `Spryker\Zed\DataExchangeExtension\Dependency\Plugin\*` interfaces |
| `SprykerFeature\Zed\ProductExperienceManagement\Business\Export\PlaceholderProvider\ExportPlaceholderProviderInterface` | `Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ColumnPlaceholderProviderInterface`, returned by `ImportSchemaPluginInterface::getPlaceholderProvider()` |
| `ProductExperienceManagementFacadeInterface` methods `getImportJobCollection()`, `createImportJobCollection()`, `createImportJobRunCollection()`, `getImportJobRunCollection()`, `getImportJobRunErrorCollection()`, `exportData()`, `processNextPendingRun()` | The same methods on `Spryker\Zed\DataExchange\Business\DataExchangeFacadeInterface` |
| `SprykerFeature\Zed\ProductExperienceManagement\Communication\Console\ImportJobRunConsole` | `Spryker\Zed\DataExchange\Communication\Console\ImportJobRunConsole` |
| `ProductExperienceManagementDependencyProvider::PLUGINS_IMPORT_SCHEMA`, `PLUGINS_IMPORT_PRE_PROCESSOR`, `PLUGINS_IMPORT_POST_PROCESSOR` | `DataExchangeDependencyProvider::getImportSchemaPlugins()`, `getImportPreProcessorPlugins()`, `getImportPostProcessorPlugins()` |
| Engine settings in `ProductExperienceManagementConfig`: `IMPORT_ERROR_DISPLAY_THRESHOLD`, `getImportCsvBatchSize()`, `getExportCsvBatchSize()`, `getImportMaxFileSizeString()`, `getAllowedMimeTypesWithExtensions()`, `getImportFileSystemName()`, `getExportFileSystemName()` | The same settings in `Spryker\Zed\DataExchange\DataExchangeConfig` |
| `Orm\Zed\ProductExperienceManagement\Persistence\SpyImportJob*` entities and queries | `Orm\Zed\DataExchange\Persistence\SpyImportJob*` |
| `ImportJob*`, `ImportStep*`, and `ImportPublishEvent` transfers defined in `ProductExperienceManagement` | The same transfers defined in `DataExchange` and `DataExchangeExtension` |
| Back Office URLs `/product-experience-management/{job,run,export,template}` | `/data-exchange/{job,run,export,template}` |
| Filesystem entries `product-experience-management-imports` and `product-experience-management-exports` | `data-exchange-imports` and `data-exchange-exports` |

</div>

To upgrade, follow the steps below.

### 1) Update the module

```bash
composer require spryker/data-exchange:"^0.1.0" spryker-feature/product-experience-management:"^5.0.0" --update-with-dependencies
```

The module requires `spryker/data-exchange-extension` only; the engine `spryker/data-exchange` is required by the project, as in the command above.

### 2) Register the product schema plugin

Before 5.0.0, the product plugin was registered in the module's own dependency provider. The engine now reads its plugins from the `DataExchange` dependency provider:

**src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Spryker\Zed\DataExchange\DataExchangeDependencyProvider as SprykerDataExchangeDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\ProductCsvImportSchemaPlugin;

class DataExchangeDependencyProvider extends SprykerDataExchangeDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface>
     */
    protected function getImportSchemaPlugins(): array
    {
        return [
            new ProductCsvImportSchemaPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportSchemaPluginInterface>
     */
    protected function getExportSchemaPlugins(): array
    {
        return [
            new ProductCsvImportSchemaPlugin(),
        ];
    }
}
```

The engine resolves the import, the template download, and the job creation through `getImportSchemaPlugins()`, and the export with data through `getExportSchemaPlugins()`; the product plugin implements both sides, so it is registered in both stacks. If your project overrides `getImportSchemaPlugins()`, `getImportPreProcessorPlugins()`, or `getImportPostProcessorPlugins()` in `Pyz\Zed\ProductExperienceManagement\ProductExperienceManagementDependencyProvider`, move the overrides to the class above and remove them from the old provider.

### 3) Rename the filesystem entries

Rename the two entries under `FileSystemConstants::FILESYSTEM_SERVICE` in every configuration file where they are defined, usually `config/Shared/config_default.php` and the environment-specific files:

| OLD NAME | NEW NAME |
| --- | --- |
| `product-experience-management-imports` | `data-exchange-imports` |
| `product-experience-management-exports` | `data-exchange-exports` |

Keep the adapter, bucket, and path settings of each entry. The environment variables that provide the buckets, `SPRYKER_S3_PEM_IMPORT_BUCKET` and `SPRYKER_S3_PEM_EXPORT_BUCKET`, keep their names; the `key` and `secret` settings are not used by the IAM adapter and can be dropped. The engine reads the files of existing import runs from the renamed entries, so the files remain accessible as long as the new entries point at the same storage. If you prefer to keep the old names, override `getImportFileSystemName()` and `getExportFileSystemName()` in `Pyz\Zed\DataExchange\DataExchangeConfig` instead.

### 4) Update the navigation

Point the **Import** and **Export** pages of the `import-export` node at the new bundle:

**config/Zed/navigation.xml**

```xml
<import>
    <bundle>data-exchange</bundle>
    <controller>job</controller>
    <action>index</action>
</import>
<export>
    <bundle>data-exchange</bundle>
    <controller>export</controller>
    <action>index</action>
</export>
```

### 5) Update the console command registration

Replace the import of the console command in `src/Pyz/Zed/Console/ConsoleDependencyProvider.php`:

```php
use Spryker\Zed\DataExchange\Communication\Console\ImportJobRunConsole;
```

The command name `import:job:run` and the scheduler entry `import-job-run` are unchanged.

### 6) Move engine configuration overrides

If your project overrides engine settings in `Pyz\Zed\ProductExperienceManagement\ProductExperienceManagementConfig`, move them to `Pyz\Zed\DataExchange\DataExchangeConfig`. This applies to `IMPORT_ERROR_DISPLAY_THRESHOLD`, `getImportCsvBatchSize()`, `getExportCsvBatchSize()`, `getImportMaxFileSizeString()`, `getAllowedMimeTypesWithExtensions()`, `getImportFileSystemName()`, and `getExportFileSystemName()`. The product-specific settings `getProductConcreteStatuses()` and `getProductConcreteStatusActive()` stay in `ProductExperienceManagementConfig`.

### 7) Update custom import steps and schema plugins

If your project contains its own import steps or schema plugins, update them as follows:

- Replace `implements \SprykerFeature\Zed\ProductExperienceManagement\Business\Dependency\Plugin\ImportStepInterface` with `implements \Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportStepInterface`. Steps that extend `AbstractProductCsvImportStep` need no change; its `createImportStepError()` and `createImportPublishEvent()` helpers are unchanged. In `ProductCsvImportSearchStep`, `ProductCsvImportPriceStep`, and `ProductCsvImportPriceStoreStep`, the nullable helpers `resolveAbstractSku()` and `resolveConcreteSku()` were renamed to `findAbstractSku()` and `findConcreteSku()`; update subclasses that call them.
- Replace the imports of `ImportSchemaPluginInterface`, `ExportSchemaPluginInterface`, `ExportStepInterface`, `ExportDataProviderInterface`, `ImportPreProcessorPluginInterface`, and `ImportPostProcessorPluginInterface` with the interfaces of the same names in `Spryker\Zed\DataExchangeExtension\Dependency\Plugin`.
- Implement the new `getPlaceholderProvider()` method in every schema plugin. `getType()`, `getSchema()`, and `getPlaceholderProvider()` now live in `SchemaPluginInterface`, the parent of `ImportSchemaPluginInterface` and `ExportSchemaPluginInterface`; a plugin that implements the export side must also be registered in `getExportSchemaPlugins()`. It returns a `ColumnPlaceholderProviderInterface` with the values of the placeholders used in the plugin's schema. Before 5.0.0, the engine used the product placeholder provider for every job type.

### 8) Update Back Office ACL rules

Back Office ACL rules and group rules are defined by bundle, controller, and action. Rules that grant the Import & Export pages through the `product-experience-management` bundle no longer match the moved pages, so the affected users lose access after the upgrade. Add rules for the `data-exchange` bundle with the controllers `job`, `run`, `export`, and `template` to the same groups, or widen the existing rules, before the upgrade is deployed.

### 9) Update facade and entity references

- Replace calls to the removed `ProductExperienceManagementFacadeInterface` methods listed in the table above with the same methods on `DataExchangeFacadeInterface`, available through `$container->getLocator()->dataExchange()->facade()`.
- Replace references to `Orm\Zed\ProductExperienceManagement\Persistence\SpyImportJob*` classes with `Orm\Zed\DataExchange\Persistence\SpyImportJob*`.
- Replace links to `/product-experience-management/job`, `/product-experience-management/run`, `/product-experience-management/export`, and `/product-experience-management/template` with the `/data-exchange/` counterparts, including in end-to-end tests.
- Move project-level overrides of the engine from the `ProductExperienceManagement` module directory to the `DataExchange` module directory: a Propel schema that extends the `spy_import_job*` tables goes from `src/Pyz/Zed/ProductExperienceManagement/Persistence/Propel/Schema/` to `src/Pyz/Zed/DataExchange/Persistence/Propel/Schema/` with the namespace `Orm\Zed\DataExchange\Persistence` and the package `src.Orm.Zed.DataExchange.Persistence`; Twig overrides of the Import & Export pages go from `src/Pyz/Zed/ProductExperienceManagement/Presentation/` to `src/Pyz/Zed/DataExchange/Presentation/`. Transfer definitions and Back Office translations need no move: transfers are merged by name across modules, and the translation keys of the pages are unchanged.

### 10) Regenerate the code and the caches

```bash
console transfer:generate
console propel:install
console navigation:build-cache
console router:cache:warm-up:backoffice
console translator:generate-cache
console cache:empty-all
```

Build the Back Office frontend so that the export page's JavaScript is published from its new location:

```bash
console frontend:zed:build
```

{% info_block warningBox "Verification" %}

Log in to the Back Office and verify the following:

- **Import & Export&nbsp;> Import** lists the existing import jobs, and **Create Import Job** offers **products-csv-import** as a type.
- Uploading a CSV file for an existing job creates a run, and `console import:job:run` processes it.
- **Import & Export&nbsp;> Export** downloads a CSV file for an existing job.

{% endinfo_block %}
