---
title: Back Office category CSV import and export feature overview
description: Import and export the category tree in bulk through the Back Office using CSV files with one row per category, including stores, localized names, meta data, and images.
last_updated: Dec 17, 2026
template: concept-topic-template
label: early-access
---

The *Back Office Category CSV Import and Export* feature lets Back Office users import and export categories in bulk through CSV files. It is the category data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature: the engine stores import jobs and runs, processes uploaded files in batches, records per-row errors, and provides the Back Office **Import & Export** pages, while this feature contributes the *category-csv-import* job type through the `ProductExperienceManagement` module, provided by `CategoryCsvSchemaPlugin`, next to the product CSV job types of the [Back Office Product CSV Import and Export](/docs/pbc/all/product-experience-management/latest/back-office-product-csv-import-and-export-feature-overview.html) feature. One row describes one category with its parent, additional parents, stores, template, flags, sort order, localized names and meta data, and images, so a single file creates a complete tree after a destructive deployment.

For the import and export workflow, the template download, and the error handling, see [Data Exchange Jobs feature overview](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html). To manage single categories in the Back Office, see [Category Management feature overview](/docs/pbc/all/product-information-management/latest/base-shop/feature-overviews/category-management-feature-overview.html). To load categories during a deployment from `category.csv` and `category_store.csv`, see [Categories data import](/docs/pbc/all/product-information-management/latest/base-shop/import-and-export-data/categories-data-import/categories-data-import.html).

## Supported category data

| DATA | IMPORT | EXPORT | SCOPE |
| --- | --- | --- | --- |
| Categories | Yes | Yes | Category code, template, the active, in-menu, clickable, and searchable flags, sort order |
| Tree structure | Yes | Yes | Parent category and additional parents by category code |
| Store assignments | Yes | Yes | Semicolon-separated store names |
| Localized names and meta data | Yes | Yes | Name, meta title, meta description, meta keywords per locale |
| Category images | Yes | Yes | The `default` image set per locale, small and large image URLs per sort order. Image sets with another name are neither imported nor exported. |
| URLs | Generated | No | Generated from the name per locale; a changed parent moves the URLs of the subtree. A changed URL leaves a permanent redirect from the old URL, for the category and every descendant whose URL changes, as the Back Office does. |

## Import file structure

To check the expected file structure, download the template of the import job or export the existing categories. The exported file uses the same structure as the import file and lists parents before their children, so it imports back unchanged.

Each CSV row describes one category. A row with a new *Category Code* creates the category, a row with an existing code updates it. Codes match regardless of case. The codes are the category keys of the shop.

An empty cell clears the value of an optional field. A required field cannot be emptied: the row is rejected, as the Back Office rejects the form. To keep the current value of a field, remove its column from the file. The columns are processed as follows:

<div class="width-100">

| COLUMN | RULE |
| --- | --- |
| *Category Code* | Required. Creates the category or updates it. |
| *Parent Category Code* | The parent must exist in the shop or in an earlier row of the file. A shop has one root category: an empty cell is accepted only for the root category itself, or for a new category when the shop has no root yet. Every other category names its parent, for example the root category of the shop. A changed parent moves the category and its subtree, including their URLs. |
| *Additional Parent Category Codes* | Optional, category codes separated by `;`. Every additional parent creates a second node of the category under that parent. An empty cell removes the additional parents of the category. When an additional parent is removed, the categories placed under the removed node move under the former additional parent. |
| *Stores* | Store names separated by `;`. A store must exist and the parent category must be assigned to it. An empty cell removes every store of the category, as in the Back Office, and a new category gets no stores. Without the column, a new category inherits the stores of the parent and an existing category keeps its stores. A filled cell sets the stores of this category only, the import does not propagate the change down the tree as the Back Office does: when you remove a store from a parent, or move a category under a parent with fewer stores, remove that store from the child categories in their own rows as well. |
| *Template* | Required when the column is in the file. The name of a category template. Without the column, a new category gets *Catalog (default)*. |
| *Active*, *In Menu*, *Clickable*, *Searchable* | `yes` or `no`. Cannot be empty: no value is assumed for an empty cell. To keep the current value, remove the column from the file. A new category created from a file without the column gets `no`. |
| *Sort Order* | A whole number: the order of the category under its parent. Cannot be empty. To keep the current value, remove the column from the file. |
| *Name ({locale})* | Required in every locale of the shop for a new category, and cannot be emptied for an existing one. Another category on the same level must not have the same name in any locale. |
| *Meta Title ({locale})*, *Meta Description ({locale})*, *Meta Keywords ({locale})* | Optional. An empty cell clears the value. |
| *Image Small ({image_locale}-{sort_order})*, *Image Large ({image_locale}-{sort_order})* | Optional, absolute `http` or `https` URLs. Each sort order is one image of the `default` image set of the locale. The images of a locale named in the row replace that locale's `default` set as a whole. The locale `Default` fills the `default` set of every locale whose image cells are empty. When every image cell of a locale is empty and the `Default` cells too, the `default` set of the locale is emptied. Without image columns for a locale, its images are kept, unless the row has filled *Default* image cells: they replace the `default` set of that locale as well. When only one size of an image is filled, both sizes get its URL. |

</div>

When the same code appears in several rows of a file, every row is applied in file order and the last row wins.

The following file creates a small tree under an existing category and assigns `watches` to a second parent:

```csv
Category Code,Parent Category Code,Additional Parent Category Codes,Stores,Active,In Menu,Clickable,Searchable,Sort Order,Name (DE-DE),Name (EN-US)
outdoor,demoshop,,DE;AT,yes,yes,yes,yes,50,Outdoor,Outdoor
tents,outdoor,,DE;AT,yes,yes,yes,yes,10,Zelte,Tents
campaigns,demoshop,,DE;AT,yes,no,yes,yes,10,Aktionen,Campaigns
watches,outdoor,campaigns,DE;AT,yes,yes,yes,yes,20,Outdoor-Uhren,Outdoor watches
```

## Row and file errors

A rejected row gets one error per problem, all with its row number, and is counted as failed once. Nothing is written for it, the other rows of the batch are imported. When the code of a row is empty or too long, only the problems of the other cells are reported, because the parents, the stores of the parent and the names cannot be checked without the code. When the parent is rejected, the stores of the parent and the names on the same level are not checked. A row is rejected when:

- the category code is empty or longer than 255 characters;
- the parent or an additional parent does not exist in the shop or above in the file, is the category itself, or is a descendant of the category, which would create a cycle;
- the parent is empty for a category other than the root category while the shop already has a root category, or a root category gets a parent;
- a store does not exist, or the parent category is not assigned to it;
- the template cell is empty, the template does not exist, or a new category has no template column while the shop has no default template *Catalog (default)*;
- a flag is empty or not `yes` or `no`, or the sort order is empty or not a whole number;
- a new category has no name in one of the locales, or the name of an existing category is emptied;
- another category on the same level, in the shop or earlier in the file, already has the name;
- an image URL is not an absolute `http` or `https` URL;
- the URL generated from the name is already used by another page.

The header of the file is validated once before the first batch, as for every Data Exchange job type: a missing *Category Code* column, a column that names a locale the shop does not have (for example *Name (EN)*) or an image column without an image number rejects the whole file, with one error per header problem in the run details.

## Import steps

The job type runs three steps per batch of rows. The validation step applies the rules above and keeps the rejected rows from the other steps. The write step rejects a row whose URL is already used by another page. It writes each remaining row in its own database transaction, directly and without the category facade, like the category data import of a deployment: the category with its localized attributes, the store assignments, the main node and the nodes under the additional parents with the closure table, and the URLs of the node and of its subtree in every locale. The image step then writes the `default` image sets of the rows that have image columns, for the whole batch, as the product image steps do. The Back Office plugins of the category form do not run: the store assignments of the children are not changed with the parent. A changed URL leaves a permanent redirect from the old one, as in the Back Office. The steps collect the Publish and Synchronize events of the written categories, their ancestors and descendants, of a new root category, of the URLs, of the category images, and of the products assigned to a moved subtree; the engine triggers them after the batch, so the Storefront receives the categories while the run is still going. The engine turns the entity events off for the run, so the listeners that react to entity events only do not run: the category data in the product search documents and the navigation links to category URLs are not updated by the import. To republish them, run `console publish:trigger-events` for the affected resources after the import.

## Export

The export writes one row per category of the shop, parents before their children, with the columns of the job's schema: the codes of the parent and of the additional parents, the stores, the template, the flags, the sort order, the localized names and meta data, and the URLs of the `default` image set per locale. Images of image sets with another name, for example a set created in the Back Office under a name other than `default`, are not exported. The exported file can be imported again without errors and without changes.

## Placeholders in the category schema

The values come from `CategoryPlaceholderProvider` of the `ProductExperienceManagement` module and reflect the data of the shop at the time the template or the export is generated.

<div class="width-100">

| COLUMN PATTERN | PLACEHOLDER VALUES |
| --- | --- |
| `Name ({locale})`, `Meta Title ({locale})`, `Meta Description ({locale})`, `Meta Keywords ({locale})` | `{locale}`: every locale of the shop. |
| `Image Small ({image_locale}-{sort_order})`, `Image Large ({image_locale}-{sort_order})` | `{image_locale}`: every locale of the shop and `Default`; `{sort_order}`: `1` up to the largest number of images a `default` image set has in the shop. |

</div>

## Related Developer documents

| INSTALLATION GUIDES | TUTORIALS AND HOWTOS |
| --- | --- |
| [Install the Back Office Category CSV Import and Export feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-category-csv-import-and-export-feature.html) | [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html) |
| [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html) | |
