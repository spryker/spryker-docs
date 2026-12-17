---
title: Data Exchange Jobs feature overview
description: Import and export data in bulk with schema-driven jobs, asynchronous runs, batch processing, and per-row error reporting, independent of the data type.
last_updated: Dec 17, 2026
template: concept-topic-template
label: early-access
---

The *Data Exchange Jobs* feature lets you move data into and out of Spryker in bulk through files. A *job* defines what data is exchanged and which columns the file has, a *run* processes one uploaded file asynchronously, and every rejected row is counted, and recorded with its row number and reason up to the run's error row limit. The feature is provided by the `DataExchange` module and is independent of the data it moves: the data types are plugged in by other modules. Products are the first data type, provided by the [Product Experience Management](/docs/pbc/all/product-experience-management/latest/product-experience-management.html) capability.

Back Office users manage jobs, runs, exports, and templates under **Import & Export**. The engine behind the pages exposes the same operations through its facade, so other interfaces can drive it.

## Terminology

| TERM | DEFINITION |
| --- | --- |
| Import job | A reusable definition that specifies the job type (for example, *products-csv-import*); the schema plugin of the type maps the file headers to system properties. An import job is created once and referenced when uploading files and when exporting. |
| Import job run | A single execution of an import job. Each run is linked to one uploaded CSV file and tracks the processing status, the row counts, and the errors. Runs are processed asynchronously by the `import:job:run` console command. |
| Job type | The key that links an import job to the schema plugin that handles its data, for example *products-csv-import*. |
| Schema | The list of columns of the file, stored on the import job when the job is created. Each column maps the header in the file (for example, `Name ({locale})`) to a system property name (for example, `name.{locale}`). |
| Placeholder | A variable part of a column header in curly braces, such as `{locale}` or `{store}`. A placeholder provider supplies the values, and the engine expands the column once per value when it builds the template and the export file. |
| Schema plugin | The plugin that provides the schema, the import steps, the placeholder provider, and optionally the export steps for one job type. A data type costs one schema plugin, one import step per concern, and one line in the project's dependency provider. |
| Import step | A unit of work in the import pipeline. Each step handles one concern of the data type (for example, the product itself, its prices, or its images) and receives every batch of rows in order. Steps validate and persist rows and report errors and publish events. |
| Export step | The export counterpart of an import step. Each export step fills the columns of its concern for a batch of rows. |
| Configurable step | An import step that defines options a Back Office user sets when creating a job, for example the price format of the product import. The chosen values are also passed to the export data provider and the export steps through `importJobConfiguration`. |
| Job configuration | The option values of the configurable steps of a job, stored on the job as `{stepKey: {configurationKey: value}}` when the job is created. The configuration can't be changed afterward and is passed to the steps of every run and export of the job. |

## Modules

| MODULE | RESPONSIBILITY |
| --- | --- |
| `spryker/data-exchange` | The engine: import jobs, job runs, run errors, the Back Office **Import & Export** pages, the `import:job:run` and `import:job:prune` console commands, batch processing, and file storage. |
| `spryker/data-exchange-extension` | The plugin interfaces a data type implements to plug into the engine. |
| `spryker-feature/product-experience-management` | The product data types: `ProductCsvSchemaPlugin` with the *products-csv-import* schema and the product import and export steps, and `SimpleProductCsvSchemaPlugin` with the *simple-product-csv-import* schema that describes an abstract product and its concrete product in one row. See [Back Office product CSV import and export feature overview](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html). |
| `spryker/glossary` | The glossary data type: `GlossaryCsvSchemaPlugin` with the *glossary-csv-import* schema, one row per glossary key with one translation column per locale. See [Back Office glossary CSV import and export feature overview](/docs/pbc/all/miscellaneous/latest/back-office-glossary-csv-import-and-export-feature-overview.html). |
| `spryker-feature/product-experience-management` | The category data type: `CategoryCsvSchemaPlugin` with the *category-csv-import* schema, one row per category with its parents, stores, localized names and meta data, and images. See [Back Office category CSV import and export feature overview](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/back-office-category-csv-import-and-export-feature-overview.html). |
| `spryker-feature/customer-experience-management` | The company data type: `CompanyBusinessUnitCsvSchemaPlugin` with the *company-business-unit-csv-import* schema, one row per business unit with its company, parent business unit, contact data, and addresses with their labels. See [Back Office company business unit CSV import and export feature overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/company-account-feature-overview/back-office-company-business-unit-csv-import-and-export-feature-overview.html). |

## Seeded import jobs

The project ships an import job for every job type, so Back Office users can upload files without creating a job first. The jobs are seeded by the data import of the `import-job` entity: `\Spryker\Zed\DataExchange\Communication\Plugin\DataImport\ImportJobDataImportPlugin` reads `data/import/common/common/import_job.csv`, which is listed in the `data/import/local/full_*.yml` import configurations.

The CSV file has the following columns:

| COLUMN | DESCRIPTION |
| --- | --- |
| `reference` | The unique reference of the job, for example `products-csv-import`. |
| `type` | The job type. When `definition` is empty and the type has no registered import schema plugin, the row fails with `Import job "<reference>": No schema found for job type "<type>".` With a non-empty `definition`, the job is created even if the type has no schema plugin. |
| `name` | The name of the job shown in the Back Office, for example `Products CSV Import`. |
| `description` | The description of the job. Optional. |
| `definition` | The column mapping stored on the job as a JSON array. When empty, the job gets the schema of the schema plugin of its type. Imports, exports, and templates always use the current schema of the schema plugin, not this column. A run of a job whose type has no schema plugin fails with `Unhandled exception during import: No schema plugin found for job type "<type>".` |
| `configuration` | The [job configuration](#terminology) as a JSON object `{"stepKey":{"configurationKey":"value"}}`. When empty, the job gets no configuration. The demo jobs `products-csv-import` and `simple-product-csv-import` use `{"prices":{"price_format":"."}}`. An option with several values takes a list, for example `{"company_roles":{"role_names":["Buyer","Approver"]}}` for the company business unit import. |

A row whose reference already has a job is skipped, so importing the file again changes nothing, and jobs created in the Back Office are kept. An invalid `configuration` value fails its row: the import report lists the error, and the other rows are still imported. With the `--throw-exception` option, the first invalid row stops the import. The row fails with one of the following errors:

- Not valid JSON:

  ```text
  The column "configuration" of import job "products-csv-import" is not valid JSON, got: ...
  ```

- Valid JSON, but not a JSON object:

  ```text
  The column "configuration" of import job "products-csv-import" must be empty or a JSON object like {"stepKey":{"configurationKey":"value"}}, got: ...
  ```

- A JSON object that fails the validation of a job created in the Back Office, for example an unknown step or configuration key, a step value that isn't an object, or a value that isn't allowed:

  ```text
  Import job "products-csv-import": Value "x" is not allowed for configuration "prices.price_format".
  ```

  Unlike in the Back Office, a missing required configuration is allowed in the import.

Users can still create further jobs of the same type in the Back Office.

## Import job run statuses

Every import job run has one of the following statuses:

| STATUS | DESCRIPTION |
| --- | --- |
| *receiving* | The uploaded file is being stored. A run in this status is never claimed for processing. |
| *pending* | The file is stored, and the run waits for `import:job:run` to claim it. |
| *processing* | A worker has claimed the run and imports the file. |
| *done* | Every row was imported successfully. |
| *imported_with_errors* | At least one row was imported successfully and at least one row failed. |
| *failed* | The run imported no row: the file was empty, every row failed, or the file was rejected or could not be stored. A run is also marked as *failed* when a step threw an exception or the run used up its attempts; the rows of the batches processed before that stay imported. |

A run moves from *receiving* to *pending* to *processing*, and then to one of the final statuses *done*, *imported_with_errors*, or *failed*. When the uploaded file can't be stored, the run moves from *receiving* directly to *failed*.

## Import workflow

1. A Back Office user creates an import job that defines the job type, or uses one of the [seeded import jobs](#seeded-import-jobs). The engine copies the schema of the matching schema plugin to the job.
2. The user uploads a CSV file against the import job. The engine creates an import job run with the *receiving* status, stores the file, and then switches the run to *pending*. A *receiving* run is never claimed.
3. The `import:job:run` console command, scheduled to run every minute, claims the oldest claimable run and marks it as *processing*. One invocation processes up to `getImportJobRunsPerInvocation()` runs (default 1) and exits; the next scheduled invocation continues with the runs still claimable. For details, see [Import run processing](#import-run-processing).
4. The engine checks the header row of the file once, before the first batch, and rejects a file whose header cannot be imported. See [Error handling](#error-handling). Then it reads the file in batches of 1000 rows. The headers are mapped to system property names using the schema of the schema plugin registered for the job type, and rows whose number of columns differs from the header row are recorded as errors.
5. Each batch passes through the import steps of the schema plugin in order. A step validates and persists its part of the row and reports an error for every row it rejects. After the batch has passed through all steps, the engine calls `resetCache()` on every step that implements `CacheResettableImportStepInterface`, so lookup caches live for one batch only.
6. After a batch has passed through every step, the engine triggers the publish events the steps reported for the batch, deduplicated within the batch, through `EventFacade::triggerBulk()`, before it reads the next batch. Imported data appears on the Storefront while the run is still going, and only the events of one batch are held in memory. An entity changed by several batches is published once per batch. The rows themselves are committed as each step persists them; there is no transaction around the run.
7. The run gets its final status with the number of processed, successful, and failed rows: *done* when every row succeeded, *imported_with_errors* when at least one row succeeded and at least one failed, and *failed* when no row succeeded, for example, for an empty file or when every row failed. The run is also marked as *failed* when a step threw an exception; the exception message is recorded as a run error. In that case the rows and the publish events of the batches processed before the failure are already persisted and triggered; only the events of the failing batch are dropped.

A row is counted as failed when at least one step rejected it. The other steps still process the row, so a data type should validate before it persists.

The post-processor plugins run after a completed import. An exception thrown by a post-processor is recorded as a run error and keeps the status of the run.

## Import jobs and runs in the Back Office

On the **Import & Export&nbsp;> Import** page, the job list shows the number of runs of every job per status: **Success Runs**, **Runs With Errors** (*imported_with_errors*), **Processing Runs**, **Pending Runs**, and **Failed Runs**. Every import job has two actions:

- **View** opens the page of the job.
- **Create Run** opens the upload page, where you download the CSV template of the job and upload a filled file. After the upload, the page of the job opens with the new run in its run history.

When you create an import job, the **Options** tab of the form shows the options of the configurable steps of the selected job type, for example the [price format](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html#price-format) of the product import or the [company roles](/docs/pbc/all/customer-relationship-management/latest/base-shop/company-account-feature-overview/back-office-company-business-unit-csv-import-and-export-feature-overview.html#company-roles-of-new-companies) of the company business unit import. The tab reloads when you change **Type** and is hidden for a job type without configurable steps. Configuration errors are shown as page messages. The values are stored on the job once, when it is created, and can't be changed afterward.

The page of an import job has the **Back to Jobs** and **Create Run** buttons and the following sections:

- **General**: the name, reference, type, and description of the job.
- **Options**: the options stored on the job when it was created, grouped by import step. The options are read-only because a job can't be changed after it's created. An option the job doesn't store is shown as *Not set*. The section isn't shown for a job type without options.
- **Run history**: the runs of the job with their status, row counts, and dates, 10 runs per page by default. The status is shown as a colored, translated label. The search box finds a run by its number. **Details** opens the page of the run.

The page of a run shows its status as a colored, translated label, the row counts, the number of processing attempts in the **Attempts** row, and the errors. The **Job Configuration** block shows the options the job was created with; an option of a job created before job configuration existed is shown as *Not set*. **Back to Job** returns to the page of the job. The **Original File** row shows the name of the uploaded file:

- If the file is stored, the name is a link that downloads the stored file unchanged under its original name.
- If the stored file no longer exists in the import file system, the name isn't a link, and an info icon explains that the file is no longer available.
- If the file was never stored, or if the import file system can't be read, the name isn't a link and has no icon. A file system that can't be read is logged as an error, and the page and the errors of the run stay available.

## Import run processing

Before processing a run, `import:job:run` claims it and holds it with a time-limited lease, so several workers can run the command in parallel without processing the same run twice. When an invocation processes several runs, it claims each run separately.

- **Claim:** The worker picks the oldest claimable run: a *pending* run, or a *processing* run whose lease is not set or has expired because its worker stopped. The claim is a conditional update: if another worker claims the same run first, the update affects no row and the worker does nothing. A successful claim sets `claimed_by` to a unique worker token and `lease_expires_at` to now plus `getImportJobRunLeaseDurationInMinutes()` (default 5 minutes), increments `attempt_count`, records `import_started_at`, and resets the counters of a previous attempt. When the run was claimed before, the error rows recorded by the previous attempt are deleted in the same transaction, so the error list of the run never shows a row twice.
- **Progress:** After every batch, the worker writes the processed, successful, and failed line counters, `number_of_omitted_error_rows`, and `number_of_processed_bytes`, and renews the lease. Each write applies only while `claimed_by` still holds the token of the worker.
- **Progress percentage:** `ImportJobRunTransfer.progressPercentage` is the number of processed bytes divided by the file size, capped at 100. It is `null` when the processed bytes or the file size are unknown, for example, for an empty file.
- **Retries:** A run whose worker stopped is reclaimed by the next worker once the lease expires, and the import of the file starts again from the first row. A run is claimed at most `getImportJobRunMaxAttempts()` times (default 3); a run that reached this number is not claimed again. Before each run is claimed, `import:job:run` marks abandoned *processing* runs that used up their attempts as *failed* with the run error *Import stopped after 3 attempts: every attempt ended before the run was finished.* Runs marked as *failed* are not retried.
- **Lost claim:** When another worker has taken over the run, the progress write of the original worker affects no row. The original worker stops before the next batch without an error. Progress and the final status are written only while the run is still *processing* and claimed by the same worker: when the claim is lost, the worker doesn't overwrite the result of the other worker, records no error, and doesn't execute the post-processor plugins. The batches the original worker wrote are already published.

The lease is renewed after every batch, so it must exceed the longest time between two renewals: the pre-processors plus the first batch, or any later batch. Otherwise, a run that is still being processed is reclaimed by another worker. If one batch can take longer than the lease, increase the lease duration or decrease `getImportCsvBatchSize()` (default 1000 rows). Lease timestamps are written and compared in the time zone returned by `getImportJobRunLeaseTimeZone()` (default UTC), regardless of the PHP default time zone of the worker.

## Limits and performance

- The `import:job:run` command processes up to `getImportJobRunsPerInvocation()` claimable runs per invocation, oldest first (default 1 in `DataExchangeConfig`), and exits; the next scheduled invocation continues the queue. With the default and the one-minute schedule, one worker processes about one run per minute; a pending run waits until the runs queued before it are done. To process several runs in parallel, run the command from several workers.
- The engine calls `resetCache()` after each batch, and once more when a run fails with an exception, on every import step that implements `CacheResettableImportStepInterface`, and disables Propel instance pooling for the duration of the run, so the lookup caches of the steps and the ORM instance pool do not grow with the number of rows. The publish events are triggered after every batch, so only the events of one batch are held in memory.
- The import reads the file in batches; the batch size is `getImportCsvBatchSize()` in `DataExchangeConfig` (default 1000 rows). The maximum upload size is `getImportMaxFileSizeString()` (default 50 MB).
- The original file of a run and an export file are read from their file system and sent to the browser in chunks of `getImportFileDownloadChunkSize()` (default 1 MiB), so a download needs about that much memory, whatever the size of the file.
- A run stores at most `getImportJobRunErrorRowLimit()` row errors (default 1000, set in the Back Office), whatever the size of the file, so one bad file cannot fill the error table. Rejected rows past the limit are still counted; see [Error handling](#error-handling).
- The export runs synchronously inside the HTTP request of the **Export** page and pages through the data with `getExportCsvBatchSize()` (default 1000 rows). A very large export can hit the web server timeout or the PHP memory limit; split such data sets by job or raise the limits for the Back Office.

## Run retention and pruning

Finished runs and their stored files accumulate with every upload. To keep the database and the import file system from growing without limit, the `import:job:prune` console command, scheduled daily at 03:00, deletes old runs together with their stored file and their error rows. Export files are kept in the export file system; clean them up with a rule of the storage, for example an S3 lifecycle expiration rule.

The command deletes runs with the *done*, *imported_with_errors*, or *failed* status, and abandoned *receiving* runs, whose `updated_at` is older than the retention period. *pending* and *processing* runs are never deleted. The retention period is 90 days by default. To change it, in the Back Office, go to **Configuration&nbsp;> Data Exchange&nbsp;> Import&nbsp;> Import Job Runs** and set **Import Job Run Retention**. The setting has the global scope and accepts 1 or more days.

The command prints `Done. Pruned N import job run(s).` and one error line for every run that could not be deleted. When at least one run could not be deleted, the command exits with code 1. A retention period or a prune batch size below 1 stops the command with an exception before any run is deleted.

## Export workflow

1. A Back Office user selects an import job on the **Export** page and triggers the export.
2. The engine takes the schema of the schema plugin registered for the job type and expands the placeholders in the column headers with the values of the schema plugin's placeholder provider.
3. The export data provider of the schema plugin returns the rows in batches of 1000, and the export steps fill the columns.
4. The resulting CSV file is stored in the export filesystem and streamed to the user.

A job type is exportable only if a plugin implementing `ExportSchemaPluginInterface` is registered for it in `getExportSchemaPlugins()`. The **Export** page lists every import job.

When an export fails, the user is redirected to the **Import & Export&nbsp;> Export** page with an error message instead of an error page:

| PROBLEM | ERROR MESSAGE |
| --- | --- |
| The export file can't be written to the export file system, for example because of a wrong S3 bucket or missing IAM permissions. The cause is logged. | `The export file could not be stored. Please check the file system configuration.` |
| The export file can't be read from the export file system. The cause is logged. | `The export file could not be read. Please check the file system configuration.` |
| The job type has no export plugin. | No export schema plugin found for job type "customers-csv-import". |

An export of a job that doesn't exist opens a 404 page with the message *Import job with reference "unknown-job" not found.*

## Template download

For every import job, users can download a CSV template that contains the header row with placeholders expanded and no data rows. The template shows the expected file format before the import file is prepared.

## Error handling

### File errors

Before the first batch, the engine checks the header row of the file. Blank lines before it are skipped and a UTF-8 byte-order mark is removed. The file is rejected as a whole when the header has any of the following problems:

| PROBLEM | ERROR MESSAGE |
| --- | --- |
| The columns are separated by another character than the comma, for example a semicolon. | This CSV file is not using comma as column separation. Update the file to use comma ',' as column separation and try again. |
| A column has no name. | One or more of the column are empty. All columns should have names defined in the first row of the file. |
| A column is not part of the job's schema. | 'Colour' is not a valid column name. |
| A placeholder in a column name has a value the shop does not have, for example a locale. | 'Name (fr_FR)' is not a valid column name: 'fr_FR' is not a known locale. |
| An image number in a column name is not a whole number. | 'Image small (en_US-first)' is not a valid column name: 'first' is not a whole number. |
| A required column is missing. | The 'Abstract SKU' column is missing. Add it to the header row. |

A rejected file gets one error per problem, without a row number, and each message starts with *The file was rejected, no rows were imported:*. The run is marked as *failed*, the processed, successful, and failed row counts are 0, and no import step is called.

### Row errors

When a run rejects a row, the row is skipped and an error is recorded with the row number and a message. A row with several problems gets one error per problem, all with its row number, and is counted as failed once. The run detail page shows the processed, successful, and failed row counts. Up to 10 errors are displayed inline; larger error sets are offered as a downloadable CSV file that contains every stored error of the run, read in batches of `getImportErrorExportBatchSize()` (default 1000). The threshold is defined by `getImportErrorDisplayThreshold()` in `DataExchangeConfig`.

A run stores at most `getImportJobRunErrorRowLimit()` row errors. To change the limit, in the Back Office, go to **Configuration&nbsp;> Data Exchange&nbsp;> Import&nbsp;> Import Job Runs** and set **Import Job Run Error Row Limit** (default 1000, 1 or more); the `IMPORT_JOB_RUN_ERROR_ROW_LIMIT` constant of `DataExchangeConfig` applies only until `configuration:sync` has loaded the setting. Every error a step reports and every column count mismatch counts against the limit, so a row that several steps reject takes several slots. A rejected row past the limit is still counted in the failed line counter and in `number_of_omitted_error_rows` of the run, but no error row is written. Errors without a row number, such as an exception thrown by a step or a post-processor, are always stored. When errors were omitted, the run detail page and the errors page show how many errors were stored and how many were counted but not stored, and the downloaded CSV file ends with a line that states how many errors were counted but not stored. If the error row limit resolves to a value below 1, for example a project value of the `IMPORT_JOB_RUN_ERROR_ROW_LIMIT` constant before `configuration:sync`, a run fails at its first row error with `The import job run error row limit must be 1 or greater, 0 given.`

## Related Developer documents

| INSTALLATION GUIDES | TUTORIALS AND HOWTOS |
| --- | --- |
| [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html) | [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html) |
| [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html) | |
| [Install the Back Office Glossary CSV Import and Export feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-back-office-glossary-csv-import-and-export-feature.html) | |
| [Install the Back Office Category CSV Import and Export feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-category-csv-import-and-export-feature.html) | |
| [Install the Back Office Company Business Unit CSV Import and Export feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-company-business-unit-csv-import-and-export-feature.html) | |
