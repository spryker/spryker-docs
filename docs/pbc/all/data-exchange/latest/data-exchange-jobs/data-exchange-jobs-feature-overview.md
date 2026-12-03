---
title: Data Exchange Jobs feature overview
description: Import and export data in bulk with schema-driven jobs, asynchronous runs, batch processing, and per-row error reporting, independent of the data type.
last_updated: Dec 2, 2026
template: concept-topic-template
---

The *Data Exchange Jobs* feature lets you move data into and out of Spryker in bulk through files. A *job* defines what data is exchanged and which columns the file has, a *run* processes one uploaded file asynchronously, and every rejected row is recorded with its row number and reason. The feature is provided by the `DataExchange` module and is independent of the data it moves: the data types are plugged in by other modules. Products are the first data type, provided by the [Product Experience Management](/docs/pbc/all/product-experience-management/latest/product-experience-management.html) capability.

Back Office users manage jobs, runs, exports, and templates under **Import & Export**. The engine behind the pages exposes the same operations through its facade, so other interfaces can drive it.

## Terminology

| TERM | DEFINITION |
| --- | --- |
| Import job | A reusable definition that specifies the job type (for example, *products-csv-import*) and the column schema used to map file headers to system properties. An import job is created once and referenced when uploading files and when exporting. |
| Import job run | A single execution of an import job. Each run is linked to one uploaded CSV file and tracks the processing status, the row counts, and the errors. Runs are processed asynchronously by the `import:job:run` console command. |
| Job type | The key that links an import job to the schema plugin that handles its data, for example *products-csv-import*. |
| Schema | The list of columns of the file, stored on the import job when the job is created. Each column maps the header in the file (for example, `Name ({locale})`) to a system property name (for example, `name.{locale}`). |
| Placeholder | A variable part of a column header in curly braces, such as `{locale}` or `{store}`. A placeholder provider supplies the values, and the engine expands the column once per value when it builds the template and the export file. |
| Schema plugin | The plugin that provides the schema, the import steps, the placeholder provider, and optionally the export steps for one job type. A data type costs one schema plugin, one import step per concern, and one line in the project's dependency provider. |
| Import step | A unit of work in the import pipeline. Each step handles one concern of the data type (for example, the product itself, its prices, or its images) and receives every batch of rows in order. Steps validate and persist rows and report errors and publish events. |
| Export step | The export counterpart of an import step. Each export step fills the columns of its concern for a batch of rows. |

## Modules

| MODULE | RESPONSIBILITY |
| --- | --- |
| `spryker/data-exchange` | The engine: import jobs, job runs, run errors, the Back Office **Import & Export** pages, the `import:job:run` console command, batch processing, and file storage. |
| `spryker/data-exchange-extension` | The plugin interfaces a data type implements to plug into the engine. |
| `spryker-feature/product-experience-management` | The product data types: `ProductCsvSchemaPlugin` with the *products-csv-import* schema and the product import and export steps, and `SimpleProductCsvSchemaPlugin` with the *simple-product-csv-import* schema that describes an abstract product and its concrete product in one row. See [Back Office product CSV import and export feature overview](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html). |
| `spryker/glossary` | The glossary data type: `GlossaryCsvSchemaPlugin` with the *glossary-csv-import* schema, one row per glossary key with one translation column per locale. See [Back Office glossary CSV import and export feature overview](/docs/pbc/all/miscellaneous/latest/back-office-glossary-csv-import-and-export-feature-overview.html). |
| `spryker-feature/product-experience-management` | The category data type: `CategoryCsvSchemaPlugin` with the *category-csv-import* schema, one row per category with its parents, stores, localized names and meta data, and images. See [Back Office category CSV import and export feature overview](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/back-office-category-csv-import-and-export-feature-overview.html). |
| `spryker-feature/customer-experience-management` | The company data type: `CompanyBusinessUnitCsvSchemaPlugin` with the *company-business-unit-csv-import* schema, one row per business unit with its company, parent business unit, contact data, and addresses with their labels. See [Back Office company business unit CSV import and export feature overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/company-account-feature-overview/back-office-company-business-unit-csv-import-and-export-feature-overview.html). |

## Seeded import jobs

An import job for every registered job type is created when the project is installed. `DataExchangeInstallerPlugin`, registered in the project's `Installer` dependency provider, runs with `console setup:init-db` and creates one import job per plugin in `getImportSchemaPlugins()` that has no job yet. The job gets the type key as its reference (for example, `products-csv-import`, `glossary-csv-import`, `category-csv-import`, or `company-business-unit-csv-import`) and a name derived from it (`Products Csv Import`). The plugin only adds the jobs that are missing, so running the command again changes nothing, and jobs created in the Back Office are kept. Users can still create further jobs of the same type in the Back Office.

## Import workflow

1. A Back Office user creates an import job that defines the job type, or uses one of the [seeded import jobs](#seeded-import-jobs). The engine copies the schema of the matching schema plugin to the job.
2. The user uploads a CSV file against the import job. The engine stores the file and creates an import job run with the *pending* status.
3. The `import:job:run` console command, scheduled to run every minute, claims the oldest claimable run and marks it as *processing*. One invocation processes up to `getImportJobRunsPerInvocation()` runs (default 1) and exits; the next scheduled invocation continues with the runs still claimable. For details, see [Import run processing](#import-run-processing).
4. The engine checks the header row of the file once, before the first batch, and rejects a file whose header cannot be imported. See [Error handling](#error-handling). Then it reads the file in batches of 1000 rows. The headers are mapped to system property names using the job's schema, and rows whose number of columns differs from the header row are recorded as errors.
5. Each batch passes through the import steps of the schema plugin in order. A step validates and persists its part of the row and reports an error for every row it rejects. After the batch has passed through all steps, the engine calls `resetCache()` on every step that implements `CacheResettableImportStepInterface`, so lookup caches live for one batch only.
6. After the last row, the engine triggers the publish events reported by the steps, so that Storefront data is updated once per entity. The rows themselves are committed as each step persists them; there is no transaction around the run.
7. The run is marked as *done* with the number of processed, successful, and failed rows. The run is marked as *failed* when no row was processed, when every row failed, or when a step threw an exception; the exception message is recorded as a run error. In that case the rows of the batches processed before the failure stay in the database, and the publish events collected so far are not triggered.

A row is counted as failed when at least one step rejected it. The other steps still process the row, so a data type should validate before it persists.

The post-processor plugins run after a completed import. An exception thrown by a post-processor is recorded as a run error and keeps the status of the run.

## Import jobs and runs in the Back Office

On the **Import & Export&nbsp;> Import** page, every import job has two actions:

- **View** opens the page of the job.
- **Create Run** opens the upload page, where you download the CSV template of the job and upload a filled file. After the upload, the page of the job opens with the new run in its run history.

The page of an import job has the **Back to Jobs** and **Create Run** buttons and the following sections:

- **General**: the name, reference, type, and description of the job.
- **Options**: the options stored on the job when it was created, grouped by import step. The options are read-only because a job can't be changed after it's created. An option the job doesn't store is shown as *Not set*. The section isn't shown for a job type without options.
- **Run history**: the runs of the job with their status, row counts, and dates, 10 runs per page by default. The search box finds a run by its number. **Details** opens the page of the run.

The page of a run shows its status, row counts, job configuration, and errors. **Back to Job** returns to the page of the job. The **Original File** row shows the name of the uploaded file:

- If the file is stored, the name is a link that downloads the stored file unchanged under its original name.
- If the stored file no longer exists in the import file system, the name isn't a link, and an info icon explains that the file is no longer available.
- If the file was never stored, or if the import file system can't be read, the name isn't a link and has no icon. A file system that can't be read is logged as an error, and the page and the errors of the run stay available.

## Import run processing

Before processing a run, `import:job:run` claims it and holds it with a time-limited lease, so several workers can run the command in parallel without processing the same run twice. When an invocation processes several runs, it claims each run separately.

- **Claim:** The worker picks the oldest claimable run: a *pending* run, or a *processing* run whose lease is not set or has expired because its worker stopped. The claim is a conditional update: if another worker claims the same run first, the update affects no row and the worker does nothing. A successful claim sets `claimed_by` to a unique worker token and `lease_expires_at` to now plus `getImportJobRunLeaseDurationInMinutes()` (default 5 minutes), increments `attempt_count`, records `import_started_at`, and resets the counters of a previous attempt. When the run was claimed before, the error rows recorded by the previous attempt are deleted in the same transaction, so the error list of the run never shows a row twice.
- **Progress:** After every batch, the worker writes the processed, successful, and failed line counters, `number_of_omitted_error_rows`, and `number_of_processed_bytes`, and renews the lease. Each write applies only while `claimed_by` still holds the token of the worker.
- **Progress percentage:** `ImportJobRunTransfer.progressPercentage` is the number of processed bytes divided by the file size, capped at 100. It is `null` when the processed bytes or the file size are unknown, for example, for an empty file.
- **Retries:** A run whose worker stopped is reclaimed by the next worker once the lease expires, and the import of the file starts again from the first row. A run is claimed at most `getImportJobRunMaxAttempts()` times (default 3); a run that reached this number is not claimed again. Runs marked as *failed* are not retried.
- **Lost claim:** When another worker has taken over the run, the progress write of the original worker affects no row. The original worker stops before the next batch without an error. The final *done* or *failed* status is written under the same condition: when the claim is lost, the worker doesn't overwrite the result of the other worker, records no error, and doesn't execute the post-processor plugins. The publish events collected from the batches processed so far are still triggered.

The lease is renewed after every batch, so it must exceed the longest time between two renewals: the pre-processors plus the first batch, or any later batch. Otherwise, a run that is still being processed is reclaimed by another worker. If one batch can take longer than the lease, increase the lease duration or decrease `getImportCsvBatchSize()` (default 1000 rows). Lease timestamps are written and compared in the time zone returned by `getImportJobRunLeaseTimeZone()` (default UTC), regardless of the PHP default time zone of the worker.

## Limits and performance

- The `import:job:run` command processes up to `getImportJobRunsPerInvocation()` claimable runs per invocation, oldest first (default 1 in `DataExchangeConfig`), and exits; the next scheduled invocation continues the queue. With the default and the one-minute schedule, one worker processes about one run per minute; a pending run waits until the runs queued before it are done. To process several runs in parallel, run the command from several workers.
- The engine calls `resetCache()` after each batch, and once more when a run fails with an exception, on every import step that implements `CacheResettableImportStepInterface`, and disables Propel instance pooling for the duration of the run, so the lookup caches of the steps and the ORM instance pool do not grow with the number of rows. The publish events reported by the steps are collected until the end of the run.
- The import reads the file in batches; the batch size is `getImportCsvBatchSize()` in `DataExchangeConfig` (default 1000 rows). The maximum upload size is `getImportMaxFileSizeString()` (default 50 MB).
- The original file of a run is read from the import file system and sent to the browser in chunks of `getImportFileDownloadChunkSize()` (default 1 MiB), so a download needs about that much memory, whatever the size of the file.
- A run stores at most `getImportJobRunErrorRowLimit()` row errors (default 1000), whatever the size of the file, so one bad file cannot fill the error table. Rejected rows past the limit are still counted; see [Error handling](#error-handling).
- The export runs synchronously inside the HTTP request of the **Export** page and pages through the data with `getExportCsvBatchSize()` (default 1000 rows). A very large export can hit the web server timeout or the PHP memory limit; split such data sets by job or raise the limits for the Back Office.

## Export workflow

1. A Back Office user selects an import job on the **Export** page and triggers the export.
2. The engine resolves the schema of the job and expands the placeholders in the column headers with the values of the schema plugin's placeholder provider.
3. The export data provider of the schema plugin returns the rows in batches of 1000, and the export steps fill the columns.
4. The resulting CSV file is stored in the export filesystem and streamed to the user.

A job type is exportable only if a plugin implementing `ExportSchemaPluginInterface` is registered for it in `getExportSchemaPlugins()`. The **Export** page lists every import job; exporting a job whose type has no export plugin is rejected with an error.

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

When a run rejects a row, the row is skipped and an error is recorded with the row number and a message. A row with several problems gets one error per problem, all with its row number, and is counted as failed once. The run detail page shows the processed, successful, and failed row counts. Up to 10 errors are displayed inline; larger error sets are offered as a downloadable CSV file. The threshold is defined by `getImportErrorDisplayThreshold()` in `DataExchangeConfig`.

A run stores at most `getImportJobRunErrorRowLimit()` row errors (default 1000 in `DataExchangeConfig`). Every error a step reports and every column count mismatch counts against the limit, so a row that several steps reject takes several slots. A rejected row past the limit is still counted in the failed line counter and in `number_of_omitted_error_rows` of the run, but no error row is written. Errors without a row number, such as an exception thrown by a step or a post-processor, are always stored. When errors were omitted, the run detail page, the errors page, and the downloaded CSV file state how many errors were stored and how many were counted but not stored. The limit must be `1` or greater; a run fails with an exception otherwise.

## Related Developer documents

| INSTALLATION GUIDES | TUTORIALS AND HOWTOS |
| --- | --- |
| [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html) | [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html) |
| [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html) | |
| [Install the Back Office Glossary CSV Import and Export feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-back-office-glossary-csv-import-and-export-feature.html) | |
| [Install the Back Office Category CSV Import and Export feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-category-csv-import-and-export-feature.html) | |
| [Install the Back Office Company Business Unit CSV Import and Export feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-company-business-unit-csv-import-and-export-feature.html) | |
