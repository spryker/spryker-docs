---
title: Back Office product CSV import and export feature overview
description: Import and export product data in bulk through the Back Office using CSV files with schema-driven column mapping.
last_updated: Dec 17, 2026
template: concept-topic-template
label: early-access
---

The *Back Office Product CSV Import and Export* feature lets Back Office users import and export product data in bulk through CSV files. It is the product data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature: the engine stores import jobs and runs, processes uploaded files in batches, records per-row errors, and provides the Back Office **Import & Export** pages, while this feature contributes two job types through the `ProductExperienceManagement` module: *products-csv-import* with one row per abstract or concrete product, provided by `ProductCsvSchemaPlugin`, and *simple-product-csv-import* with one row per simple product, provided by `SimpleProductCsvSchemaPlugin`. Both types share the column schema, the import steps, and the export steps; see [Simple product CSV](#simple-product-csv) for the differences.

For the import and export workflow, the template download, and the error handling, see [Data Exchange Jobs feature overview](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html). To manage products programmatically instead of through files, see [Products Backend API](/docs/pbc/all/product-experience-management/latest/products-backend-api.html).

## Supported product data

For both schemas, the following data is imported and exported:

| DATA | IMPORT | EXPORT | SCOPE |
| --- | --- | --- | --- |
| Abstract and concrete products | Yes | Yes | Core product data, approval status, active state |
| Localized names and descriptions | Yes | Yes | Per locale |
| Localized attributes | Yes | Yes | Per locale, key=value pairs separated by semicolons. A pair without `=` rejects the row. |
| Store assignments | Yes | Yes | Semicolon-separated names of existing stores. A filled cell replaces the stores of the abstract product: stores missing from the cell are unassigned. |
| Categories | Yes | Yes | Semicolon-separated category keys. Category names are not accepted. A filled cell replaces the categories of the abstract product; the categories it keeps keep their sort order. |
| Tax sets | Yes | Yes | Tax set name |
| URLs | Yes | Yes | Per locale |
| Prices | Yes | Yes | Per price mode, store, currency, and dimension (gross/net), in the price format of the job. See [Price format](#price-format). |
| Stock | Yes | Yes | Per warehouse: `0`, a whole number above 0, or `NOOS` (Never Out Of Stock) |
| Shipment types | Yes | Yes | Shipment type keys |
| Product images | Yes | Yes | The `default` image set per locale and sort order, for both abstract and concrete products. Image sets with another name are neither imported nor exported. |
| Merchant assignments | Yes | Yes | Merchant reference. Merchant names are not accepted. A filled cell replaces the merchant of the abstract product. |

## Import file structure

To check the expected file structure, export the existing products of the import job. The exported file uses the same structure as the import file, so it shows how abstract and concrete products of your shop are represented across rows and which values the columns contain.

Each CSV row describes either an abstract product or a concrete product, never both:

- A row with *Abstract SKU* filled in and *Concrete SKU* empty creates or updates the abstract product.
- A row with both *Abstract SKU* and *Concrete SKU* filled in creates or updates the concrete product and assigns it to the abstract product identified by the abstract SKU.

To import an abstract product together with its concrete products in one file, place them in separate rows: one row for the abstract product, followed by one row per concrete product. The abstract product is imported before the concrete products, so both can be in the same file:

| ABSTRACT SKU | CONCRETE SKU | APPROVAL STATUS | PRODUCT STATUS |
| --- | --- | --- | --- |
| 001 |  | approved |  |
| 001 | 001_25904006 |  | active |
| 001 | 001_25904007 |  | active |
| 001 | 001_25904008 |  | active |

An abstract product row is only needed for abstract products you want to create or update. If the abstract product already exists in the system, you can import concrete products for it without adding an abstract product row: enter the SKU of the existing abstract product in the *Abstract SKU* column of each concrete product row. The following file adds two concrete products to the existing abstract product `001`:

| ABSTRACT SKU | CONCRETE SKU | APPROVAL STATUS | PRODUCT STATUS |
| --- | --- | --- | --- |
| 001 | 001_25904006 |  | active |
| 001 | 001_25904007 |  | active |

{% info_block infoBox "Info" %}

Every concrete product row needs the SKU of its abstract product in *Abstract SKU*. To describe a product with one concrete product in one row, use the *simple-product-csv-import* type.

{% endinfo_block %}

Because the row type determines which data is imported, some columns are only processed in one of the two row types:

| COLUMNS | PROCESSED IN |
| --- | --- |
| *Approval Status*, *Merchant*, *Stores*, *Categories*, *Tax Set Name*, *URL ({locale})* | Abstract product rows |
| *Product Status*, *Stock ({warehouse})*, *Shipment Types* | Concrete product rows |
| *Name ({locale})*, *Description ({locale})*, *Attributes ({locale})*, *Price (…)*, *Image {size} (…)* | Both row types |

## Empty cells

A column missing from the file keeps the current values and assignments. A missing column of a required value is the exception: it reads as an empty cell, so in *products-csv-import* a file without the *Stores*, *Approval Status*, or *Tax Set Name* column rejects every abstract product row, and a file without the *Product Status* column rejects every concrete product row. An empty cell of a column in the file updates the value:

| COLUMNS | EMPTY CELL |
| --- | --- |
| *Categories* | Removes every category assignment of the abstract product. |
| *Merchant* | Removes the merchant assignment of the abstract product. |
| *Stores* | Not allowed in an abstract product row: a product can't lose all its stores, so the row is rejected. |
| *Stock ({warehouse})* | Sets the quantity of the warehouse to `0` and turns *Never Out Of Stock* off. No stock entry is created for a warehouse the product has none in. |
| *Price (…)* | Clears that amount of the price, as the Back Office does. The price entry of the store and currency stays. No price is created when the gross and the net cell are both empty. The columns of a price type apply only to the price of that type: the empty *Price (Original-…)* cells of a product without an original price leave its default price unchanged. |
| *Shipment Types* | Removes every shipment type of the concrete product. A filled cell replaces the shipment types of the product, as the Back Office does. When a concrete product appears in several rows of a file, the last row wins. |
| *URL ({locale})* | Not allowed: a URL cannot be removed, so the row is rejected. To keep the URL, remove the column from the file. A product without any URL and without the URL column gets a URL generated from its name. |
| *Image {size} ({locale}-{sort_order})* | When both sizes of a sort order are empty, the image of that sort order is deleted from the `default` image set of the locale. A filled cell adds or replaces the image of its sort order, the images of sort orders missing from the file stay. A new product without images is not an error. |

When the same abstract SKU appears in several rows of a batch, the last row wins.

## Price format

Price files use different number formats depending on where they come from: a spreadsheet in a German locale writes `1250,50`, an ERP export might write `125050`. Every product import job has the **Prices&nbsp;> Price format** option, which tells the import how the prices of the files of this job are written. You set it in the **Options** tab when you create the job; it can't be changed afterward. The job stores it as `{"prices":{"price_format":"<value>"}}`.

| OPTION | VALUE | EXAMPLE |
| --- | --- | --- |
| Decimal point | `.` | `1250.50`. The default for new jobs created in the Back Office. |
| Decimal comma | `,` | `1250,50` |
| Cents, no separator | `none` | `125050` |

A job without a price format, created before the option existed or seeded with an empty configuration, reads prices in cents: digits only. A value such as `12.5` or `12.99` rejects the row.

With a decimal format, an amount with more fraction digits than its currency has, for example 2 for EUR, 0 for JPY, or 3 for KWD, is rounded half up to the fraction digits of the currency, without a notice. Only the first dropped digit decides:

| PRICE FORMAT | CURRENCY | VALUE IN THE FILE | IMPORTED AS |
| --- | --- | --- | --- |
| Decimal point | EUR | `2.3456` | `2.35` |
| Decimal comma | EUR | `1250,505` | `1250,51` |
| Decimal point | JPY | `1250.5` | `1251` |
| Decimal point | EUR | `1.334` | `1.33` |
| Decimal point | EUR | `1.335` | `1.34` |
| Decimal point | EUR | `1.3349` | `1.33` |

The digit from which the import rounds up is configurable; see [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html). The *Cents, no separator* format is never rounded.

Whitespace around an amount is removed. In every format, the row is rejected when an amount has a thousands separator, is negative, contains a space, or exceeds the range of the price column after rounding. The format of every price cell is validated before any product data of the row is written.

A price column whose store or currency doesn't exist in the shop rejects the whole file before any row is read, for example: `'Price (Default-XX-EUR-Gross)' is not a valid column name: 'XX' is not a known store.`

The export writes prices in the price format of the job, and in cents for a job without a price format, so an exported file can be imported again into the same job.

## Product statuses

The two product levels have their own status column. Values are case insensitive.

| COLUMN | ROW TYPE | ACCEPTED VALUES | RESULT |
| --- | --- | --- | --- |
| *Approval Status* | Abstract product row: *Concrete SKU* is empty | `draft`, `waiting_for_approval`, `approved`, `denied` | Sets the approval status of the abstract product. |
| *Product Status* | Concrete product row: *Concrete SKU* is filled in | `active`, `inactive` | `active` activates the concrete product, `inactive` deactivates it. |

*Approval Status* is required in every abstract product row and *Product Status* in every concrete product row; the other status column of a row is ignored. If the required value is empty or does not belong to the accepted values, the row is skipped and an error is reported. For example, `active` in *Approval Status* and `approved` in *Product Status* both fail validation. The export fills *Approval Status* in abstract product rows and *Product Status* in concrete product rows.

{% info_block infoBox "Info" %}

Up to version 5.* of the `ProductExperienceManagement` module, the product CSV had the *Product Status* column only, and an abstract product row carried its approval status there. See [Upgrade the ProductExperienceManagement module](/docs/pbc/all/product-experience-management/latest/install/upgrade-the-productexperiencemanagement-module.html).

{% endinfo_block %}

The approval statuses of abstract products come from the [Product Approval Process](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-approval-process-feature.html) feature, which the Product Experience Management feature requires. The statuses accepted for concrete products, and the one that activates a concrete product, are defined by `getProductConcreteStatuses()` and `getProductConcreteStatusActive()` in the module's `ProductExperienceManagementConfig`.

## Row errors

The *Abstract SKU* column is required: a file without it is rejected before any row is read. The checks run in passes, the price format first, then the row values, then the URLs and the abstract product reference: a row is reported with every error of the pass that rejects it, with its row number, and is counted as failed once. The most common errors:

| PROBLEM | ERROR MESSAGE |
| --- | --- |
| A required value is empty, for example *Abstract SKU*. | Column 'Abstract SKU' has no value for this row. This column cannot be empty, provide a value and try again. |
| A status or a tax set is empty. | Column 'Tax Set Name' has no value for this row. Provide a value and try again. Supported values are: … |
| A status, a tax set, or a shipment type is not one of the accepted values. | The 'Approval Status' value 'published' is not valid. Supported values are: draft, approved, waiting_for_approval, denied. |
| A concrete product row names an abstract product that does not exist. | Abstract product 'X' does not exist in this import file or in the system. Add it to the file as a separate line or create it outside of this import and try again. |
| The abstract product row of the concrete product, in the same batch, was rejected. | Abstract product '001' is not imported because its row 1 has errors. Fix that row and try again. |
| A store does not exist, or the stores are separated by another character than the semicolon. | The 'Stores' value 'DE,AT' is not valid. Store names should be separated by semicolon ";", for example "DE;AT" |
| An attribute is not a key=value pair. | The 'Attributes (en_US)' value 'color:Black' is not valid. Attributes should be separated by semicolon ";" and have key=value format. For example: touchscreen=Yes;color=Black |
| A merchant is given by name or does not exist. | The 'Merchant' 'Sony Experts' does not exist in the system. Provide a valid merchant reference, merchant names are not supported. |
| A category is given by name or does not exist. The row is rejected, so no data of the product changes. | The 'Categories' 'Cameras' does not exist in the system. Provide a valid category key. Category names are not supported. |
| Another page of the shop already has the URL. | Value '/en/canon-ixus-160-1' in 'URL (en_US)' already exists. Provide a unique value and retry. |
| An earlier row of the file already uses the URL for another product. | Value '/en/tent-1' in 'URL (en_US)' is already used for '002' in row 2. Provide a unique value. |
| A row gives the same URL in two locale columns. | The URL '/tent-1' in column 'URL (de_DE)' is the same as in column 'URL (en_US)'. Each locale needs its own URL. |
| A price doesn't match the [price format](#price-format) of the job. | The 'Price (Default-DE-EUR-Gross)' value '12.99' is not valid. Prices should be provided Cents, no separator (125050) format.<br>The 'Price (Default-DE-EUR-Gross)' value '1.250,50' is not valid. Prices should be provided Decimal point (1250.50) format. |
| A stock value is not 0, a whole number above 0, or NOOS. | The 'Stock (Warehouse1)' value 'ten' is not valid. Valid values are 0, an integer above 0 or NOOS (Never out of stock) |

A SKU that appears twice in the file is not reported, the later row updates the product again.

## Simple product CSV

A *simple product* is an abstract product with one concrete product. For catalogs that consist of simple products, the *simple-product-csv-import* job type describes each product in one row instead of an abstract product row followed by a concrete product row. The row is imported as both the abstract product and its concrete product, so a value in a column applies to both: the name, the description, the attributes, the prices, and the images are written to the abstract and the concrete product, while the columns processed in one row type only are written to the product they belong to. A new SKU creates the product, an existing SKU updates it. Because a simple product has exactly one concrete product, the job type imports only such products: a row is rejected when its abstract product already has a concrete product with another SKU, when its concrete product belongs to another abstract product, or when an earlier row of the same batch imports the same abstract product with another concrete product. A rejected row is reported with the row number and nothing is written for it. Products with several concrete products are imported with the *products-csv-import* type.

The schema has the same columns as *products-csv-import*. Because the row describes both products, every column is processed, and the SKU columns differ as follows:

| COLUMN | MEANING IN SIMPLE PRODUCT CSV |
| --- | --- |
| *Abstract SKU* | Required. The SKU of the abstract product. |
| *Concrete SKU* | Required. The SKU of the concrete product that the row creates or updates; it is assigned to the abstract product of the row. |
| *Approval Status* | Required. The approval status of the abstract product. |
| *Product Status* | Required. The status of the concrete product. |

The following file, imported into a job with the *Decimal point* price format, creates one simple product and updates the price of another one:

```csv
Abstract SKU,Concrete SKU,Approval Status,Product Status,Stores,Tax Set Name,Price (Default-DE-EUR-Gross)
simple-001,simple-001-1,approved,active,DE;AT,Standard Taxes,24.90
simple-002,simple-002-1,approved,active,DE,Standard Taxes,19.90
```

*Abstract SKU*, *Concrete SKU*, *Approval Status*, and *Product Status* are required columns: a file without one of them is rejected before any row is read. A row with an empty *Abstract SKU* or an empty *Concrete SKU* is skipped and reported as an error. Every other value is validated by the same rules as in *products-csv-import*. Although a row describes the abstract and the concrete product at once, each error is listed once for the row.

The export of the *simple-product-csv-import* type contains only the abstract products with exactly one concrete product, one row per product, with *Approval Status* taken from the abstract product and *Product Status* from the concrete product. Abstract products with several concrete products are left out; export them with the *products-csv-import* type.

## Placeholders in the product schema

Both product schemas use placeholders in their column headers. The values come from `ProductExportPlaceholderProvider` of the `ProductExperienceManagement` module and reflect the data of the shop at the time the template or the export is generated.

<div class="width-100">

| COLUMN PATTERN | PLACEHOLDER VALUES |
| --- | --- |
| `Name ({locale})`, `Description ({locale})`, `URL ({locale})`, `Attributes ({locale})` | `{locale}`: every locale of the stores. |
| `Price ({price_mode}-{store}-{currency}-{price_dimension})` | `{price_mode}`: the price types, for example `Default` and `Original`; `{store}`: every store; `{currency}`: every currency of the stores; `{price_dimension}`: `Gross` and `Net`. |
| `Stock ({warehouse})` | `{warehouse}`: every warehouse. |
| `Image {size} ({locale}-{sort_order})` | `{size}`: `Small` and `Large`; `{locale}`: every locale; `{sort_order}`: the sort orders of the images of the `default` image sets in the shop. |

</div>

## Related Developer documents

| INSTALLATION GUIDES | UPGRADE GUIDES | TUTORIALS AND HOWTOS |
| --- | --- | --- |
| [Install the Back Office Product CSV Import and Export feature](/docs/pbc/all/product-experience-management/latest/install/install-the-back-office-product-csv-import-and-export-feature.html) | [Upgrade the ProductExperienceManagement module](/docs/pbc/all/product-experience-management/latest/install/upgrade-the-productexperiencemanagement-module.html) | [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html) |
| [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html) | | |
