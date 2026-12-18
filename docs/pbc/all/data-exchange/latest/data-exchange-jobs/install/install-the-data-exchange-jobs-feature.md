---
title: Install the Data Exchange Jobs feature
description: Learn how to install the Data Exchange Jobs feature, the engine behind the Back Office Import & Export pages, into your Spryker project.
last_updated: Dec 8, 2026
template: feature-integration-guide-template
---

This document describes how to install the Data Exchange Jobs feature: the engine that stores import jobs and runs, processes uploaded files, and provides the Back Office **Import & Export** pages. The engine imports and exports no data on its own; a data type is added by registering a schema plugin. To install the product data type, see [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html). To add your own data type, see [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html).

## Prerequisites

Install the required features:

| NAME | VERSION | REQUIRED | INSTALLATION GUIDE |
| --- | --- | --- | --- |
| Spryker Core | {{page.release_tag}} | Required | |
| File System | {{page.release_tag}} | Required | |
| Configuration | {{page.release_tag}} | Optional | [Integrate the Configuration feature](/docs/dg/dev/integrate-and-configure/integrate-configuration-feature.html) |

The Configuration feature is needed only to change the run retention and the error row limit in the Back Office. Without it, the engine uses the defaults of `DataExchangeConfig`.

## Install feature core

### 1) Install the required modules

```bash
composer require spryker/data-exchange:"^0.8.0" spryker/data-exchange-extension:"^1.0.0" --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| DataExchange | vendor/spryker/data-exchange |
| DataExchangeExtension | vendor/spryker/data-exchange-extension |

{% endinfo_block %}

### 2) Set up configuration

#### Filesystems

The engine reads uploaded files from and writes exported files to two named filesystem entries: `data-exchange-imports` and `data-exchange-exports`. The names are returned by `getImportFileSystemName()` and `getExportFileSystemName()` of `DataExchangeConfig`; override the methods on the project level if you need different names.

##### Production (S3)

**config/Shared/config_default.php**

To enable an IAM role configuration, use `IamAws3v3FilesystemBuilderPlugin`:

```php
use Spryker\Service\FlysystemAws3v3FileSystem\Plugin\Flysystem\IamAws3v3FilesystemBuilderPlugin;
use Spryker\Shared\FileSystem\FileSystemConstants;

$config[FileSystemConstants::FILESYSTEM_SERVICE] = [
    // ... existing entries ...
    'data-exchange-imports' => [
        'sprykerAdapterClass' => IamAws3v3FilesystemBuilderPlugin::class,
        'bucket' => getenv('SPRYKER_S3_PEM_IMPORT_BUCKET') ?: '',
        'region' => getenv('AWS_REGION') ?: '',
        'path' => 'data-exchange-imports/',
    ],
    'data-exchange-exports' => [
        'sprykerAdapterClass' => IamAws3v3FilesystemBuilderPlugin::class,
        'bucket' => getenv('SPRYKER_S3_PEM_EXPORT_BUCKET') ?: '',
        'region' => getenv('AWS_REGION') ?: '',
        'path' => 'data-exchange-exports/',
    ],
];
```

If a bucket is misconfigured, for example the bucket name is wrong or the IAM role has no access to it, the export redirects to the **Export** page with the error `The export file could not be stored. Please check the file system configuration.` and logs the cause.

{% info_block warningBox "IAM authentication required" %}

These filesystems authenticate through the IAM role attached to the workload, which resolves AWS credentials automatically. Access keys (`key` and `secret`) are not supported. For more details, see [AWS S3 filesystem builder plugins](/docs/dg/dev/backend-development/data-manipulation/data-ingestion/structural-preparations/flysystem.html#aws-s3-filesystem-builder-plugins).

{% endinfo_block %}

##### Development (local filesystem)

**config/Shared/config_default-docker.dev.php**

```php
use Spryker\Service\FlysystemLocalFileSystem\Plugin\Flysystem\LocalFilesystemBuilderPlugin;
use Spryker\Shared\FileSystem\FileSystemConstants;

$config[FileSystemConstants::FILESYSTEM_SERVICE]['data-exchange-imports'] = [
    'sprykerAdapterClass' => LocalFilesystemBuilderPlugin::class,
    'root' => '/data',
    'path' => '/data/data-exchange-imports',
];

$config[FileSystemConstants::FILESYSTEM_SERVICE]['data-exchange-exports'] = [
    'sprykerAdapterClass' => LocalFilesystemBuilderPlugin::class,
    'root' => '/data',
    'path' => '/data/data-exchange-exports',
];
```

{% info_block warningBox "Verification" %}

Make sure the filesystem directories exist and are writable by the application. For local development, verify that the `/data/data-exchange-imports` and `/data/data-exchange-exports` directories are created inside the Docker container.

{% endinfo_block %}

#### Back Office settings

If the Configuration feature is installed, Back Office users can change two run settings in **Configuration&nbsp;> Data Exchange&nbsp;> Import&nbsp;> Import Job Runs**. The settings are defined in `data_exchange.configuration.yml` of the `DataExchange` module:

| SETTING | KEY | DEFAULT | MINIMUM |
| --- | --- | --- | --- |
| **Import Job Run Retention** | `data_exchange:import:job_runs:retention_in_days` | `90` | `1` |
| **Import Job Run Error Row Limit** | `data_exchange:import:job_runs:error_row_limit` | `1000` | `1` |

To load the settings, synchronize the configuration schema:

```bash
console configuration:sync
```

{% info_block warningBox "Verification" %}

In the Back Office, go to **Configuration&nbsp;> Data Exchange&nbsp;> Import&nbsp;> Import Job Runs** and make sure that the **Import Job Run Retention** setting is shown with the default value `90` and the **Import Job Run Error Row Limit** setting with the default value `1000`.

{% endinfo_block %}

#### Engine limits, run processing, and error display

The following settings are defined in `Spryker\Zed\DataExchange\DataExchangeConfig`:

| SETTING | DEFAULT | DESCRIPTION |
| --- | --- | --- |
| `IMPORT_CSV_BATCH_SIZE` | `1000` | Number of CSV rows handed to the import steps at once. |
| `EXPORT_CSV_BATCH_SIZE` | `1000` | Number of rows the export data provider returns at once. |
| `IMPORT_MAX_FILE_SIZE_MB` | `50` | Maximum size of an uploaded CSV file in megabytes. |
| `IMPORT_JOB_RUNS_PER_INVOCATION` | `1` | Number of pending import job runs one `import:job:run` invocation processes, oldest first, before the process exits. The invocation stops earlier when no pending run is left. Must be `1` or greater; the command throws an exception otherwise. |
| `IMPORT_JOB_RUN_ERROR_ROW_LIMIT` | `1000` | Maximum number of error rows stored per import job run. Rejected rows past the limit are counted in the failed line counter and in `number_of_omitted_error_rows` of the run but not stored; errors without a row number are always stored. Must be `1` or greater; a run fails with an exception otherwise. Back Office users can override the value in **Import Job Run Error Row Limit**. The value is read from the configuration, so after `configuration:sync` the schema default or the Back Office value applies, and the constant applies only until the sync. |
| `IMPORT_ERROR_DISPLAY_THRESHOLD` | `10` | Maximum number of import errors displayed inline on the import job run detail page. When a run has more stored errors than this threshold, they are offered as a downloadable CSV file instead. |
| `IMPORT_FILE_DOWNLOAD_CHUNK_SIZE` | `1048576` (1 MiB) | Number of bytes read from the import file system and sent to the browser in one step when a Back Office user downloads the original file of an import job run. A download needs about this much memory, whatever the size of the file. A value below `1` is treated as `1`. |
| `getAllowedMimeTypesWithExtensions()` | `text/csv`, `text/plain` | MIME types accepted by the upload form. |
| `IMPORT_JOB_RUN_LEASE_DURATION_IN_MINUTES` | `5` | How long a worker holds an import job run after claiming it. The lease is renewed after every batch; once it expires, another worker can reclaim the run. Must exceed the longest time between two renewals: the pre-processors plus the first batch, or any later batch. If one batch can take longer, raise the lease or lower `IMPORT_CSV_BATCH_SIZE`. |
| `IMPORT_JOB_RUN_MAX_ATTEMPTS` | `3` | How many times an import job run can be claimed. A run that reached this number of attempts is not claimed again. |
| `IMPORT_JOB_RUN_LEASE_TIME_ZONE` | `UTC` | Time zone in which lease timestamps are written and compared. Every worker uses it regardless of its PHP default time zone. |
| `IMPORT_JOB_RUN_EXHAUSTED_BATCH_SIZE` | `100` | Number of abandoned *processing* runs that used up their attempts and are marked as *failed* before each claim of `import:job:run`. The remaining runs are marked before the next claims. A value below `1` is treated as `1`. |
| `IMPORT_JOB_RUN_RETENTION_IN_DAYS` | `90` | Number of days a finished or abandoned *receiving* run is kept after its last update before `import:job:prune` deletes it. Back Office users can override the value in **Configuration&nbsp;> Data Exchange&nbsp;> Import&nbsp;> Import Job Runs&nbsp;> Import Job Run Retention**. The value is read from the configuration, so after `configuration:sync` the schema default or the Back Office value applies, and the constant applies only until the sync. |
| `IMPORT_JOB_RUN_PRUNE_BATCH_SIZE` | `100` | Number of runs `import:job:prune` deletes in one batch. A value below `1` stops the command with an exception before any run is deleted. |
| `IMPORT_ERROR_EXPORT_BATCH_SIZE` | `1000` | Number of errors read at once when a Back Office user downloads the errors of a run as a CSV file. |

To change the defaults, extend the module configuration on the project level:

**src/Pyz/Zed/DataExchange/DataExchangeConfig.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Spryker\Zed\DataExchange\DataExchangeConfig as SprykerDataExchangeConfig;

class DataExchangeConfig extends SprykerDataExchangeConfig
{
    protected const int IMPORT_ERROR_DISPLAY_THRESHOLD = 20;

    protected const int IMPORT_JOB_RUNS_PER_INVOCATION = 5;
}
```

### 3) Set up the database schema and transfer objects

Apply database changes and generate entity and transfer changes:

```bash
console propel:install
console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure that the following changes have been applied by checking your database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_import_job | table | created |
| spy_import_job_run | table | created |
| spy_import_job_run_error | table | created |
| spy_import_job_run.claimed_by | column | created |
| spy_import_job_run.lease_expires_at | column | created |
| spy_import_job_run.attempt_count | column | created |
| spy_import_job_run.number_of_processed_bytes | column | created |
| spy_import_job_run.number_of_omitted_error_rows | column | created |
| spy_import_job.configuration | column | created |

{% endinfo_block %}

{% info_block warningBox "Verification" %}

Make sure the following changes in transfer objects have been applied:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| ImportJob | class | created | src/Generated/Shared/Transfer/ImportJobTransfer |
| ImportJobRun | class | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRun.numberOfProcessedBytes | property | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRun.progressPercentage | property | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRun.claimedBy | property | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRun.leaseExpiresAt | property | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRun.attemptCount | property | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRun.numberOfOmittedErrorRows | property | created | src/Generated/Shared/Transfer/ImportJobRunTransfer |
| ImportJobRunFileInfo | class | created | src/Generated/Shared/Transfer/ImportJobRunFileInfoTransfer |
| ImportJobRunError | class | created | src/Generated/Shared/Transfer/ImportJobRunErrorTransfer |
| ImportJobCollection | class | created | src/Generated/Shared/Transfer/ImportJobCollectionTransfer |
| ImportJobRunCollection | class | created | src/Generated/Shared/Transfer/ImportJobRunCollectionTransfer |
| ImportJobRunErrorCollectionResponse | class | created | src/Generated/Shared/Transfer/ImportJobRunErrorCollectionResponseTransfer |
| ImportJobRunCollectionRequest | class | created | src/Generated/Shared/Transfer/ImportJobRunCollectionRequestTransfer |
| ImportJobRunCollectionResponse | class | created | src/Generated/Shared/Transfer/ImportJobRunCollectionResponseTransfer |
| ImportJobCollectionRequest | class | created | src/Generated/Shared/Transfer/ImportJobCollectionRequestTransfer |
| ImportJobCollectionResponse | class | created | src/Generated/Shared/Transfer/ImportJobCollectionResponseTransfer |
| ImportJobCriteria | class | created | src/Generated/Shared/Transfer/ImportJobCriteriaTransfer |
| ImportJobConditions | class | created | src/Generated/Shared/Transfer/ImportJobConditionsTransfer |
| ImportJobRunCriteria | class | created | src/Generated/Shared/Transfer/ImportJobRunCriteriaTransfer |
| ImportJobRunConditions | class | created | src/Generated/Shared/Transfer/ImportJobRunConditionsTransfer |
| ImportJobRunErrorCriteria | class | created | src/Generated/Shared/Transfer/ImportJobRunErrorCriteriaTransfer |
| ImportJobRunErrorConditions | class | created | src/Generated/Shared/Transfer/ImportJobRunErrorConditionsTransfer |
| ImportJobExportResult | class | created | src/Generated/Shared/Transfer/ImportJobExportResultTransfer |
| ImportStepResponse | class | created | src/Generated/Shared/Transfer/ImportStepResponseTransfer |
| ImportStepError | class | created | src/Generated/Shared/Transfer/ImportStepErrorTransfer |
| ImportPublishEvent | class | created | src/Generated/Shared/Transfer/ImportPublishEventTransfer |
| ImportJobRunDeleteResponse | class | created | src/Generated/Shared/Transfer/ImportJobRunDeleteResponseTransfer |
| ImportJobRunConditions.updatedBefore | property | created | src/Generated/Shared/Transfer/ImportJobRunConditionsTransfer |
| ImportJobRunConditions.idImportJobRunGreaterThan | property | created | src/Generated/Shared/Transfer/ImportJobRunConditionsTransfer |
| ImportStepConfigurationCriteria | class | created | src/Generated/Shared/Transfer/ImportStepConfigurationCriteriaTransfer |
| ImportStepConfigurationConditions | class | created | src/Generated/Shared/Transfer/ImportStepConfigurationConditionsTransfer |
| ImportStepConfigurationCollection | class | created | src/Generated/Shared/Transfer/ImportStepConfigurationCollectionTransfer |
| ExportDataProviderRequest | class | created | src/Generated/Shared/Transfer/ExportDataProviderRequestTransfer |
| ExportStepRequest | class | created | src/Generated/Shared/Transfer/ExportStepRequestTransfer |
| DataExchangeStepConfigurationCollection | class | created | src/Generated/Shared/Transfer/DataExchangeStepConfigurationCollectionTransfer |
| DataExchangeStepConfiguration | class | created | src/Generated/Shared/Transfer/DataExchangeStepConfigurationTransfer |
| DataExchangeStepConfigurationOption | class | created | src/Generated/Shared/Transfer/DataExchangeStepConfigurationOptionTransfer |
| ImportStepRequest | class | created | src/Generated/Shared/Transfer/ImportStepRequestTransfer |
| ImportJob.configuration | property | created | src/Generated/Shared/Transfer/ImportJobTransfer |
| ImportStepRequest.importJobConfiguration | property | created | src/Generated/Shared/Transfer/ImportStepRequestTransfer |
| ImportJobCollectionRequest.isMissingRequiredConfigurationAllowed | property | created | src/Generated/Shared/Transfer/ImportJobCollectionRequestTransfer |

{% endinfo_block %}

### 4) Register the schema plugins

The engine learns about job types from the schema plugins registered in the `DataExchange` dependency provider. Register one plugin per data type. The following example registers the product data type of the Product Experience Management capability; see [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html) for your own types.

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ProductCsvSchemaPlugin | Provides the *products-csv-import* job type: its column schema, import steps, export steps, and placeholder values. | Product Experience Management feature | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange |
| SimpleProductCsvSchemaPlugin | Provides the *simple-product-csv-import* job type: one row per product, imported as the abstract product and its concrete product. | Product Experience Management feature | SprykerFeature\Zed\ProductExperienceManagement\Communication\Plugin\DataExchange |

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

`getImportSchemaPlugins()` serves the import, the template download, and the job creation; `getExportSchemaPlugins()` serves the export with data. A type that is not exportable is registered in the import stack only. The same dependency provider offers `getImportPreProcessorPlugins()` and `getImportPostProcessorPlugins()` for plugins that run once before and once after the rows of a run are processed.

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and click **Create Import Job**. Make sure that every registered job type is offered in the **Type** field.

{% endinfo_block %}

### 5) Import data

The project ships one import job per job type, so the jobs are available in the Back Office without creating them by hand. The jobs are seeded by the data import of the `import-job` entity.

Create `data/import/common/common/import_job.csv` with one row per job:

```csv
reference,type,name,description,definition,configuration
products-csv-import,products-csv-import,Products CSV Import,Full product import: one row per abstract and one per concrete product.,,"{""prices"":{""price_format"":"".""}}"
simple-product-csv-import,simple-product-csv-import,Simple Product CSV Import,One row per simple product (an abstract with a single concrete).,,"{""prices"":{""price_format"":"".""}}"
```

| COLUMN | REQUIRED | DATA TYPE | DATA EXAMPLE | DATA EXPLANATION |
| --- | --- | --- | --- | --- |
| reference | ✓ | string | products-csv-import | Unique reference of the job. A row whose reference already has a job is skipped. |
| type | ✓ | string | products-csv-import | Job type. A schema plugin must be registered for it in `getImportSchemaPlugins()`. |
| name | ✓ | string | Products CSV Import | Name of the job shown in the Back Office. |
| description | | string | Full product import: one row per abstract and one per concrete product. | Description of the job. |
| definition | | JSON array | | Column mapping of the job. When empty, the job gets the schema of the schema plugin of its type. |
| configuration | | JSON object | `{"prices":{"price_format":"."}}` | Job configuration as `{"stepKey":{"configurationKey":"value"}}`. When empty, the job gets no configuration. |

Register the data import plugin:

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ImportJobDataImportPlugin | Creates an import job for every row of `import_job.csv` whose reference has no job yet. Existing jobs are kept. | Schema plugins registered | Spryker\Zed\DataExchange\Communication\Plugin\DataImport |

</div>

**src/Pyz/Zed/DataImport/DataImportDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataImport;

use Spryker\Zed\DataExchange\Communication\Plugin\DataImport\ImportJobDataImportPlugin;
use Spryker\Zed\DataImport\DataImportDependencyProvider as SprykerDataImportDependencyProvider;

class DataImportDependencyProvider extends SprykerDataImportDependencyProvider
{
    protected function getDataImporterPlugins(): array
    {
        return [
            new ImportJobDataImportPlugin(),
        ];
    }
}
```

**src/Pyz/Zed/Console/ConsoleDependencyProvider.php**

```php
use Spryker\Zed\DataExchange\DataExchangeConfig;
use Spryker\Zed\DataImport\Communication\Console\DataImportConsole;

// In getConsoleCommands():
new DataImportConsole(DataImportConsole::DEFAULT_NAME . static::COMMAND_SEPARATOR . DataExchangeConfig::IMPORT_TYPE_IMPORT_JOB),
```

**data/import/local/full_EU.yml**

```yaml
    - data_entity: import-job
      source: data/import/common/common/import_job.csv
```

Add the entry to the `full_*.yml` file of every region. To include the entity in the full import, add `DataExchangeConfig::IMPORT_TYPE_IMPORT_JOB` to `getFullImportTypes()` in `src/Pyz/Zed/DataImport/DataImportConfig.php`.

Import the jobs:

```bash
console data:import:import-job
```

An invalid `configuration` value fails its row, and the import report lists the error; the other rows are still imported. With the `--throw-exception` option, the first invalid row stops the import: a value that is not valid JSON with the error `The column "configuration" of import job "..." is not valid JSON, got: ...`, a JSON value that is not an object with the error `The column "configuration" of import job "..." must be empty or a JSON object like {"stepKey":{"configurationKey":"value"}}, got: ...`, and a JSON object that fails the validation of a job created in the Back Office, for example an unknown step or configuration key, with the error `Import job "<reference>": <validation message>`. Unlike in the Back Office, a missing required configuration is allowed in the import.

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and make sure that the list contains one job per row of the file, for example a job with the reference `products-csv-import`. Run `console data:import:import-job` again and make sure that no second job is created.

{% endinfo_block %}

### 6) Configure navigation

Add the following entry to the Back Office navigation:

**config/Zed/navigation.xml**

```xml
<import-export>
    <label>Import &amp; Export</label>
    <title>Import &amp; Export</title>
    <icon>swap_vert</icon>
    <pages>
        <import>
            <label>Import</label>
            <title>Import</title>
            <bundle>data-exchange</bundle>
            <controller>job</controller>
            <action>index</action>
            <visible>1</visible>
        </import>
        <export>
            <label>Export</label>
            <title>Export</title>
            <bundle>data-exchange</bundle>
            <controller>export</controller>
            <action>index</action>
            <visible>1</visible>
        </export>
    </pages>
</import-export>
```

Build the navigation cache:

```bash
console navigation:build-cache
```

{% info_block warningBox "Verification" %}

Log in to the Back Office and verify that the **Import & Export** section appears in the main navigation with the **Import** and **Export** sub-items.

{% endinfo_block %}

### 7) Set up console

#### Register the console commands

Register the `import:job:run` console command that processes pending import job runs:

**src/Pyz/Zed/Console/ConsoleDependencyProvider.php**

```php
use Spryker\Zed\DataExchange\Communication\Console\ImportJobRunConsole;

// In getConsoleCommands():
new ImportJobRunConsole(),
```

Register the `import:job:prune` console command that deletes old import job runs together with their stored files and errors. For details, see [Run retention and pruning](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html#run-retention-and-pruning).

**src/Pyz/Zed/Console/ConsoleDependencyProvider.php**

```php
use Spryker\Zed\DataExchange\Communication\Console\ImportJobRunPruneConsole;

// In getConsoleCommands():
new ImportJobRunPruneConsole(),
```

{% info_block warningBox "Verification" %}

Execute the following and verify it completes without errors:

```bash
console import:job:run
```

The command prints `Processing next pending import job run...` before every attempt to claim a run, `No pending import job run left.` when no run is claimable or another worker claimed the run first, and `Done. Processed N import job run(s).`, and exits with code 0. It claims and processes up to `IMPORT_JOB_RUNS_PER_INVOCATION` claimable runs (default 1), oldest first; when no run is claimable, nothing is processed. After a run, the `claimed_by`, `lease_expires_at`, and `attempt_count` columns of the run are filled in `spy_import_job_run`.

Execute the following:

```bash
console import:job:prune
```

The command prints `Done. Pruned N import job run(s).` and exits with code 0 when every run older than the retention period was deleted. *pending* and *processing* runs are never deleted.

{% endinfo_block %}

#### Configure the scheduler

Register the commands to run on a schedule, so that pending runs are picked up automatically and old runs are deleted daily:

**src/Pyz/Client/SymfonyScheduler/SymfonySchedulerConfig.php**

```php
'import-job-run' => [
    'command' => '$PHP_BIN vendor/bin/console import:job:run',
    'schedule' => '* * * * *',
],
'import-job-prune' => [
    'command' => '$PHP_BIN vendor/bin/console import:job:prune',
    'schedule' => '0 3 * * *',
],
```

Add the entries to the array that `getCronJobs()` returns. If the other entries in your file prefix the command with the `$logger` variable to redirect the output to the scheduler log, prefix these ones in the same way.

Each run is claimed by one worker at a time, so you can run the command from several workers in parallel. For how runs are claimed, leased, and reclaimed, see [Import run processing](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html#import-run-processing).

Every invocation processes up to `getImportJobRunsPerInvocation()` claimable runs (default 1) and exits; the next scheduled invocation continues the queue. With the default, runs that are queued faster than one per minute wait for a later invocation. To drain the queue faster, raise `IMPORT_JOB_RUNS_PER_INVOCATION` in the project configuration as shown in [Engine limits and error display](#engine-limits-run-processing-and-error-display).

The bound exists because PHP releases the memory a run leaves behind only when the process exits: anything a third-party step keeps stays in the process until then. The publish events are triggered after every batch, so they don't add up over a run. Keep the value small enough that the runs of one invocation fit into the `memory_limit` of the CLI process. A larger value also makes an invocation last longer than the one-minute schedule. Overlapping invocations do not process the same run, because each run is claimed by one worker at a time. A value below `1` is a configuration error: the command throws an exception and processes nothing.

{% info_block warningBox "Verification" %}

Verify that the scheduler configuration is loaded:

```bash
console scheduler:list
```

Make sure that `import-job-run` and `import-job-prune` appear in the list of scheduled tasks.

{% endinfo_block %}

### 8) Generate Back Office translations

The `DataExchange` module ships the Back Office translations of its pages, for example the run status labels (`data_exchange.import_job_run.status.receiving`, `.pending`, `.processing`, `.done`, `.failed`, and `.imported_with_errors`), the export error messages, and the *Job Configuration*, *Not set*, *General*, and *Options* labels. Generate the translation cache to load them:

```bash
console translator:generate-cache
```

{% info_block warningBox "Verification" %}

Log in to the Back Office, open the page of an import job run, and make sure that its status is shown as a label, for example *Imported with errors*, and not as a translation key.

{% endinfo_block %}

### 9) Build the Back Office frontend

The **Create Import Job** page and the **Export** page ship frontend entry points, and the **Options** tab of the job form uses the tab script of `spryker/gui`. Build the Back Office frontend to publish them:

```bash
console frontend:zed:build
```

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Export**, select a job, click **Export**, and make sure that a CSV file with the data of the selected job is downloaded.

{% endinfo_block %}
