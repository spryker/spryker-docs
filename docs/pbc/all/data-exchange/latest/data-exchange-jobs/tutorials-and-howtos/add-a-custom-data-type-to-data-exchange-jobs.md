---
title: Add a custom data type to Data Exchange Jobs
description: Learn how to import and export your own data with Data Exchange Jobs by implementing a schema plugin for the DataExchange engine.
last_updated: Dec 15, 2026
template: howto-guide-template
---

The *Data Exchange Jobs* feature is driven by the `DataExchange` module, a type-agnostic engine that does not know what data it moves. It stores import jobs and runs, reads uploaded CSV files in batches, records per-row errors, and writes export files. The data itself is handled by *schema plugins*: one plugin per job type that tells the engine which columns the file has and which steps process each batch of rows. The product CSV workflow is one such plugin, `ProductCsvSchemaPlugin` of the `ProductExperienceManagement` module.

This document shows how to add a second job type, using a customer import as the example. A new type costs one schema plugin class, one import step class per concern, and one line in the project's dependency provider. Neither the engine nor the product module changes.

For an overview of the engine, see [Data Exchange Jobs feature overview](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html).

## Prerequisites

Install the [Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html). It installs the `DataExchange` and `DataExchangeExtension` modules the plugin interfaces come from.

## 1. Define the schema plugin

The schema plugin implements `ImportSchemaPluginInterface` from the `DataExchangeExtension` module and answers four questions:

| METHOD | RETURNS |
| --- | --- |
| `getType()` | The unique job type. Back Office users pick it in the **Type** field when creating an import job, and the engine uses it to find the plugin for a run. |
| `getSchema()` | The columns of the file: for every column, the header as it appears in the file (`property_name_in_file`) and the system property name the import steps work with (`system_property_name`). The optional key `'is_required' => true` marks a column every file must have. A file without it is rejected before any row is read. Use the key on a header without placeholders. It checks the header, not the cells: the step validates the value, as the email check in section 2 does. |
| `getImportSteps()` | The import steps in processing order. |
| `getPlaceholderProvider()` | The values of the placeholders used in the column headers; see [Placeholders in column headers](#placeholders-in-column-headers). |

The engine reads `getSchema()` each time it builds the CSV template, checks and maps an uploaded file, or writes an export, so a change applies at once to every job of the type, including existing ones. The copy of the schema stored on the job (`definition`) is not used to process files.

**src/Pyz/Zed/CustomerDataExchange/Communication/Plugin/DataExchange/CustomerCsvImportSchemaPlugin.php**

```php
<?php

namespace Pyz\Zed\CustomerDataExchange\Communication\Plugin\DataExchange;

use Pyz\Zed\CustomerDataExchange\Business\ImportStep\CustomerCsvImportStep;
use Pyz\Zed\CustomerDataExchange\Business\PlaceholderProvider\EmptyPlaceholderProvider;
use Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ColumnPlaceholderProviderInterface;
use Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface;
use Spryker\Zed\Kernel\Communication\AbstractPlugin;

class CustomerCsvImportSchemaPlugin extends AbstractPlugin implements ImportSchemaPluginInterface
{
    protected const string TYPE = 'customers-csv-import';

    public function getType(): string
    {
        return static::TYPE;
    }

    /**
     * @return array<int, array<string, mixed>>
     */
    public function getSchema(): array
    {
        return [
            ['property_name_in_file' => 'Email', 'system_property_name' => 'email', 'is_required' => true],
            ['property_name_in_file' => 'First Name', 'system_property_name' => 'first_name'],
            ['property_name_in_file' => 'Last Name', 'system_property_name' => 'last_name'],
            ['property_name_in_file' => 'Salutation', 'system_property_name' => 'salutation'],
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportStepInterface>
     */
    public function getImportSteps(): array
    {
        return [
            new CustomerCsvImportStep($this->getFactory()->getCustomerFacade()),
        ];
    }

    public function getPlaceholderProvider(): ColumnPlaceholderProviderInterface
    {
        return new EmptyPlaceholderProvider();
    }
}
```

The example keeps the step and the placeholder provider in a dedicated project module, `CustomerDataExchange`, whose factory provides the `Customer` facade. Place them in the module that owns the data you import.

### Placeholders in column headers

A column header can contain placeholders in curly braces, for example `Name ({locale})` mapped to `name.{locale}`. The engine expands such a column once per placeholder value when it builds the CSV template and the export file, and it matches the expanded headers back to the system property names when it reads an uploaded file. The values come from the placeholder provider of the schema plugin:

```php
<?php

namespace Pyz\Zed\CustomerDataExchange\Business\PlaceholderProvider;

use Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ColumnPlaceholderProviderInterface;

class LocalePlaceholderProvider implements ColumnPlaceholderProviderInterface
{
    /**
     * @return array<string, array<string>>
     */
    public function getPlaceholderValues(): array
    {
        return [
            'locale' => ['de_DE', 'en_US'],
        ];
    }
}
```

The engine also checks the header of an uploaded file against these values: a column whose placeholder value the provider does not list rejects the whole file. A placeholder whose values are all whole numbers, such as an image number, accepts any whole number. A placeholder with no values removes every column that uses it. If the schema has no placeholders, as in the customer example, return an empty array:

**src/Pyz/Zed/CustomerDataExchange/Business/PlaceholderProvider/EmptyPlaceholderProvider.php**

```php
<?php

namespace Pyz\Zed\CustomerDataExchange\Business\PlaceholderProvider;

use Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ColumnPlaceholderProviderInterface;

class EmptyPlaceholderProvider implements ColumnPlaceholderProviderInterface
{
    /**
     * @return array<string, array<string>>
     */
    public function getPlaceholderValues(): array
    {
        return [];
    }
}
```

## 2. Implement the import step

An import step implements `ImportStepInterface`: `executeBatch()` receives every batch of rows of a run, in the order the steps are returned by `getImportSteps()`. A step that caches lookups also implements the optional `CacheResettableImportStepInterface`; see [Lookup caches](#lookup-caches). The engine ships no base class, so your module depends on `spryker/data-exchange-extension` only; the step builds the two transfers it reports itself:

| TRANSFER | PURPOSE |
| --- | --- |
| `ImportStepErrorTransfer` (`csvRowNumber`, `errorMessage`) | Reports that a row failed. The engine stores the error with the row number and counts the row as failed. |
| `ImportPublishEventTransfer` (`eventName`, `entityId`) | Asks the engine to trigger a publish event for an entity after the current batch has passed through every step. |

`executeBatch()` receives an `ImportStepRequestTransfer` per batch. Its `rows` are indexed by the row number: row 1 is the first record after the header row, blank records after the header are counted, and a quoted value that spans several lines is one row. Each row is indexed by the system property names of the schema columns present in the file header; a column that is not required can be missing from the file and is then missing from the row. `propertyNamesInFile` maps every system property name back to the header in the file, so that error messages can name the column the user sees. `importType` is the type of the job being run, so that one step class can serve several job types. `importJobConfiguration` holds the [job configuration](#optional-make-a-step-configurable), or an empty array when the job has none. Placeholder values in the system property names are lowercase, with `-` replaced by `_`: the header `Name (de_DE)` reaches the step as `name.de_de`.

**src/Pyz/Zed/CustomerDataExchange/Business/ImportStep/CustomerCsvImportStep.php**

```php
<?php

namespace Pyz\Zed\CustomerDataExchange\Business\ImportStep;

use Generated\Shared\Transfer\CustomerTransfer;
use Generated\Shared\Transfer\ImportPublishEventTransfer;
use Generated\Shared\Transfer\ImportStepErrorTransfer;
use Generated\Shared\Transfer\ImportStepRequestTransfer;
use Generated\Shared\Transfer\ImportStepResponseTransfer;
use Spryker\Zed\Customer\Business\CustomerFacadeInterface;
use Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportStepInterface;

class CustomerCsvImportStep implements ImportStepInterface
{
    protected const string EVENT_CUSTOMER_PUBLISH = 'Entity.spy_customer.update';

    public function __construct(protected CustomerFacadeInterface $customerFacade)
    {
    }

    public function executeBatch(ImportStepRequestTransfer $importStepRequestTransfer): ImportStepResponseTransfer
    {
        $response = (new ImportStepResponseTransfer())->setIsSuccessful(true);
        $propertyNamesInFile = $importStepRequestTransfer->getPropertyNamesInFile();

        foreach ($importStepRequestTransfer->getRows() as $rowNumber => $row) {
            if ($row['email'] === '') {
                $response->setIsSuccessful(false);
                $response->addError((new ImportStepErrorTransfer())
                    ->setCsvRowNumber($rowNumber)
                    ->setErrorMessage(sprintf('Column \'%s\' has no value for this row. This column cannot be empty, provide a value and try again.', $propertyNamesInFile['email'] ?? 'email')));

                continue;
            }

            $customerResponseTransfer = $this->customerFacade->addCustomer(
                (new CustomerTransfer())
                    ->setEmail($row['email'])
                    ->setFirstName($row['first_name'] ?? null)
                    ->setLastName($row['last_name'] ?? null)
                    ->setSalutation(($row['salutation'] ?? '') ?: null),
            );

            if (!$customerResponseTransfer->getIsSuccess()) {
                $response->setIsSuccessful(false);

                foreach ($customerResponseTransfer->getErrors() as $customerErrorTransfer) {
                    $response->addError((new ImportStepErrorTransfer())
                        ->setCsvRowNumber($rowNumber)
                        ->setErrorMessage($customerErrorTransfer->getMessageOrFail()));
                }

                continue;
            }

            $response->addPublishEvent((new ImportPublishEventTransfer())
                ->setEventName(static::EVENT_CUSTOMER_PUBLISH)
                ->setEntityId($customerResponseTransfer->getCustomerTransferOrFail()->getIdCustomerOrFail()));
        }

        return $response;
    }
}
```

The example only inserts: `addCustomer()` rejects an email that already exists, so rows imported by an earlier attempt of the run fail when the run is imported again. A production step looks the customer up by email first and calls `updateCustomer()` for an existing one.

Keep the following engine rules in mind when writing a step:

- **Steps run in the order of `getImportSteps()`.** A step that needs entities another step creates, for example the address step after the customer step, must be registered after it.
- **Every step sees every batch.** Split the work by concern, for example one step for the customer and one for its addresses, and let each step read only the columns it needs.
- **A row fails as soon as one step reports an error for it**, but the remaining steps still receive the row. Validate before you persist.
- **Steps are stateless.** A step must not depend on data from a previous batch or from another step. The only state a step may keep is a lookup cache that lives for one batch; see [Lookup caches](#lookup-caches).
- **Entity events are off while rows are written.** The engine disables the `EventBehavior` events for the duration of the run and triggers the publish events the steps returned after each batch has passed through every step, once per entity and batch. A step must not call `EventBehaviorConfig::enableEvent()` itself. Report a publish event for every entity you create or change, or Storefront data is not updated. Use the event that your entity's storage publisher subscribes to; for customers, that is `\Spryker\Shared\CustomerStorage\CustomerStorageConfig::ENTITY_SPY_CUSTOMER_UPDATE`.
- **A step must be safe to run again.** A run whose worker stopped is imported again from the first row by the next worker. Rows persisted by the earlier attempt are already in the database, so a step must update existing data instead of inserting it a second time.
- **There is no per-run setup or tear-down hook on a step.** Work that runs once per run, before or after the rows, goes into an `ImportPreProcessorPluginInterface` or `ImportPostProcessorPluginInterface` plugin (section 4).
- **An exception fails the run.** If a step throws, the engine marks the run as *failed*, records the exception message as a run error, and re-enables the entity events.

### Lookup caches

A step that resolves the same values for many rows, for example an `sku => id` map or the IDs of locales and stores, can cache them to save a query per row. Such a cache must be batch-scoped. A step that keeps one implements `Spryker\Zed\DataExchangeExtension\Dependency\Plugin\CacheResettableImportStepInterface` next to `ImportStepInterface`; the engine calls its `resetCache()` once after each batch has passed through all steps, and the step clears every cache it keeps there:

```php
class CustomerCsvImportStep implements ImportStepInterface, CacheResettableImportStepInterface
{
    /**
     * @var array<string, int|null>
     */
    protected static array $customerIdCache = [];

    public function resetCache(): void
    {
        static::$customerIdCache = [];
    }

    // executeBatch() as above, reading and filling static::$customerIdCache
}
```

This keeps the lookup caches from growing with the file, and it prevents a value cached as *missing* in one batch from shadowing an entity that another step creates in a later batch. The engine also calls `resetCache()` when a run fails with an exception, so the cache of a failed run does not survive into the next run the same process picks up. Cache plain values such as IDs, never Propel entities or transfers: an entity holds its whole row and its relations, which defeats the memory goal (the engine disables Propel instance pooling for the duration of the run for the same reason). A step without caches implements `ImportStepInterface` only, as in the example above; the engine skips it when resetting caches. The product steps of the `ProductExperienceManagement` module inherit a no-op `resetCache()` from their base class, `AbstractProductImportStep`, and the steps that cache override it.

## 3. Optional: Make the type exportable

A job type is exportable when its schema plugin also implements `ExportSchemaPluginInterface` and is registered in `getExportSchemaPlugins()` (section 4). Both interfaces extend `SchemaPluginInterface`, so one class provides `getType()`, `getSchema()`, and `getPlaceholderProvider()` for both sides, and the engine writes a CSV file with the same columns as the import file. The export needs two more classes:

| INTERFACE | PURPOSE |
| --- | --- |
| `ExportDataProviderInterface` | Returns the rows to export in batches. `getBatch(ExportDataProviderRequestTransfer $exportDataProviderRequestTransfer)` receives `columns`, `limit`, `cursor`, and `importJobConfiguration`, and returns up to `limit` rows whose primary key is greater than `cursor`, sorted by the primary key in ascending order, each with the key `ExportDataProviderInterface::INTERNAL_COLUMN_CURSOR_ID` set to the primary key. The engine takes the cursor of the last row of a batch as the `cursor` of the next call, so an unsorted batch skips rows; it stops at the first empty array, so the provider must return an empty array at the end. The cursor key never reaches the file: the engine writes only the requested `columns` of every row. |
| `ExportStepInterface` | Fills the columns of its concern. `exportRows(ExportStepRequestTransfer $exportStepRequestTransfer)` receives the batch in `rows`, the resolved column headers in `columns`, and the job configuration in `importJobConfiguration`, and returns the rows with the columns filled. The first step initializes the row structure. Key every row by the column headers in `columns` (the `property_name_in_file` values with placeholders expanded, for example `Email`), not by the system property names: the engine writes `$row[$header]` and leaves any other key out of the file. |

```php
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportStepInterface>
     */
    public function getExportSteps(): array
    {
        return [
            new CustomerCsvExportStep($this->getFactory()->getCustomerFacade()),
        ];
    }

    public function getExportDataProvider(): ExportDataProviderInterface
    {
        return new CustomerExportDataProvider($this->getFactory()->getCustomerQuery());
    }
```

If the type is not exportable, register the plugin in `getImportSchemaPlugins()` only. The CSV template is still available for its import jobs; an export of such a job is rejected with an error.

### Optional: Make a step configurable

When the behavior of a step depends on a choice the job creator makes, for example the format of the prices in the file, make the step configurable. The Back Office then shows the options of the step in the **Options** tab of the job creation form, and the chosen values are stored on the job when it is created. They can't be changed afterward.

An import step becomes configurable by implementing `\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ConfigurableDataExchangeStepInterface`. Its `getStepConfiguration()` returns a `DataExchangeStepConfigurationCollectionTransfer` with a `stepKey`, a name and description of the step, and one `DataExchangeStepConfigurationTransfer` per configuration:

| CONFIGURATION TYPE | CONSTANT | REQUIREMENTS |
| --- | --- | --- |
| `radio` | `CONFIGURATION_TYPE_RADIO` | One radio button per option. Needs at least one `DataExchangeStepConfigurationOptionTransfer` in `configurationOptions`. |
| `multiselect` | `CONFIGURATION_TYPE_MULTISELECT` | One checkbox per option. Needs at least one `DataExchangeStepConfigurationOptionTransfer` in `configurationOptions`. The value is the list of the selected option values. When no option is selected, an optional configuration stores an empty list, and a required one is rejected. The options listed in `defaultConfigurationValues` are preselected; `defaultConfigurationOption` isn't used. An option with `isDisabled` is shown selected and can't be cleared. It isn't part of the stored value, so the step applies it at run time, whatever the job stores. The job page shows it before the selected options; a job that stores no value for the configuration shows *Not set*. |
| `autocomplete` | `CONFIGURATION_TYPE_AUTOCOMPLETE` | A searchable select that loads its options from `optionsDataSourceUrl`, a select2 endpoint that returns `{"results":[{"id":"...","text":"..."}]}`. Any string value is accepted when the job is created, so the step must validate the value at run time. |

The `stepKey` must be unique within the job type, and every `configurationKey` must be unique within its step. A step with nothing to choose, for example a `multiselect` without options, returns the collection without configurations: the engine then skips the step, and a job type with only such steps shows no **Options** tab.

```php
use Generated\Shared\Transfer\DataExchangeStepConfigurationCollectionTransfer;
use Generated\Shared\Transfer\DataExchangeStepConfigurationOptionTransfer;
use Generated\Shared\Transfer\DataExchangeStepConfigurationTransfer;
use Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ConfigurableDataExchangeStepInterface;

class CustomerCsvImportStep implements ImportStepInterface, ConfigurableDataExchangeStepInterface
{
    public function getStepConfiguration(): DataExchangeStepConfigurationCollectionTransfer
    {
        $newsletterOption = (new DataExchangeStepConfigurationOptionTransfer())
            ->setValue('subscribe')
            ->setLabel('Subscribe to the newsletter');

        return (new DataExchangeStepConfigurationCollectionTransfer())
            ->setStepKey('customers')
            ->setStepName('Customers')
            ->setStepDescription('How imported customers are created.')
            ->addConfiguration((new DataExchangeStepConfigurationTransfer())
                ->setConfigurationKey('newsletter')
                ->setConfigurationName('Newsletter')
                ->setConfigurationType(static::CONFIGURATION_TYPE_RADIO)
                ->setIsConfigurationRequired(true)
                ->setDefaultConfigurationOption($newsletterOption)
                ->addConfigurationOption($newsletterOption)
                ->addConfigurationOption((new DataExchangeStepConfigurationOptionTransfer())
                    ->setValue('skip')
                    ->setLabel('Do not subscribe')));
    }

    // executeBatch() reads $importStepRequestTransfer->getImportJobConfiguration()['customers']['newsletter'] ?? null
}
```

The values are stored on the job as `{stepKey: {configurationKey: value}}` and passed to every step in the `importJobConfiguration` property of `ImportStepRequestTransfer`, `ExportDataProviderRequestTransfer`, and `ExportStepRequestTransfer`. When the job has no configuration, the property is an empty array, so read a value with a fallback, as shown in the example. A `multiselect` value is stored as a list, for example `{"company_roles":{"role_names":["Buyer","Approver"]}}`.

`DataExchangeFacade::createImportJobCollection()` validates the configuration of a new job and returns the following errors:

| PROBLEM | ERROR MESSAGE |
| --- | --- |
| The job type has no configurable step with the step key. | Step "%s" has no configuration for this job type. |
| The value of a step key is not a JSON object. | Configuration of step "%s" must be an object. |
| The step has no configuration with the configuration key. | Configuration "%s" does not exist for this job type. |
| A required configuration has no value. | Configuration "%s" is required. |
| A `radio` configuration has a value that is not one of its options, or a `multiselect` configuration has a list item that is not one of its options. | Value "%s" is not allowed for configuration "%s". |
| A `multiselect` configuration has a value that is not a list. | Configuration "%s" must be a list of option values. |
| A `multiselect` configuration has the same option more than once. | Value "%s" is selected more than once for configuration "%s". |
| A job with the same reference exists. | An import job with the reference "%s" already exists. Choose a different name. |
| The job type has no schema plugin, and the job has no column definition. | No schema found for job type "%s". |

In *Step "%s" has no configuration for this job type.* and *Configuration of step "%s" must be an object.*, `%s` is the step key, for example `prices`. In *Configuration "%s" does not exist for this job type.*, *Configuration "%s" is required.*, and *Configuration "%s" must be a list of option values.*, it's `stepKey.configurationKey`, for example `prices.price_format`. *Value "%s" is not allowed for configuration "%s".* and *Value "%s" is selected more than once for configuration "%s".* name the rejected value first; for a `multiselect` configuration, they name the first rejected list item.

## 4. Register the schema plugin

Register the plugin in the `DataExchange` dependency provider of your project:

**src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Pyz\Zed\CustomerDataExchange\Communication\Plugin\DataExchange\CustomerCsvImportSchemaPlugin;
use Spryker\Zed\DataExchange\DataExchangeDependencyProvider as SprykerDataExchangeDependencyProvider;
use SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange\ProductCsvSchemaPlugin;

class DataExchangeDependencyProvider extends SprykerDataExchangeDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface>
     */
    protected function getImportSchemaPlugins(): array
    {
        return [
            new ProductCsvSchemaPlugin(),
            // ... the other schema plugins of the project
            new CustomerCsvImportSchemaPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportSchemaPluginInterface>
     */
    protected function getExportSchemaPlugins(): array
    {
        return [
            new ProductCsvSchemaPlugin(),
            // ... the other schema plugins of the project
            new CustomerCsvImportSchemaPlugin(), // only when the plugin implements ExportSchemaPluginInterface, see section 3
        ];
    }
}
```

Register the plugin in `getExportSchemaPlugins()` only if it implements `ExportSchemaPluginInterface` (section 3).

The same dependency provider offers two optional hooks that run once per import run, before and after the rows are processed: `getImportPreProcessorPlugins()` with `ImportPreProcessorPluginInterface` and `getImportPostProcessorPlugins()` with `ImportPostProcessorPluginInterface`. Both receive the `ImportJobRunTransfer` of the run. Post-processors run only when the run finished, not when it failed with an exception or was taken over by another worker. The plugins run for the runs of every job type, and `ImportJobRunTransfer` doesn't carry the type: a plugin for one type reads the job by its `importJobReference` with `DataExchangeFacade::getImportJobCollection()` and returns early for the other types.

## 5. Verify the new type

1. In the Back Office, go to **Import & Export&nbsp;> Import** and click **Create Import Job**. Make sure that **customers-csv-import** is offered in the **Type** field, and create a job with it. To ship the job with the project instead, add a row for it to `data/import/common/common/import_job.csv` and run `console data:import:import-job`; see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#import-data).
2. In the job row, click **Create Run**. Under *Step 1: Download Template*, click **Download CSV Template**. The file contains one header row with the columns of `getSchema()`.
3. Fill in a few rows, upload the file under *Step 2: Upload Filled CSV* with **Upload & Queue Import**, and process the run:

```bash
console import:job:run
```

4. On the page of the job, which opens after the upload, click **Details** next to the run in **Run history**. The status is **Imported with errors** when the step rejected some rows, for example a row without an email, **Failed** when it rejected every row, and **Done** only when every row succeeded. The counters show the processed, successful, and failed rows, and rows rejected by the step are listed with their row number and message.

## Related topics

- [Data Exchange Jobs feature overview](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html)
- [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html)
- [Back Office product CSV import and export feature overview](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html)
