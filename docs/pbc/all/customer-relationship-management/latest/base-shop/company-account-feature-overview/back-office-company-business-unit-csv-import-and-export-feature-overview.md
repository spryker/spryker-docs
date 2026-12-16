---
title: Back Office company business unit CSV import and export feature overview
description: Import and export companies with their business unit trees, addresses, and address labels in bulk through the Back Office using CSV files with one row per business unit.
last_updated: Dec 15, 2026
template: concept-topic-template
---

The *Back Office Company Business Unit CSV Import and Export* feature lets Back Office users import and export companies, their business units, and the business unit addresses in bulk through CSV files. It is the company data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature. The engine stores import jobs and runs, processes uploaded files in batches, records per-row errors, and provides the Back Office **Import & Export** pages. This feature contributes the *company-business-unit-csv-import* job type through the `CustomerExperienceManagement` module, provided by `CompanyBusinessUnitCsvSchemaPlugin`. One row describes one business unit with its company, its parent business unit, its contact data, and its addresses, so a single file creates the companies with their business unit trees after a destructive deployment.

For the import and export workflow, the template download, and the error handling, see [Data Exchange Jobs feature overview](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html). To manage single companies and business units in the Back Office, see [Company Account feature overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/company-account-feature-overview/company-account-feature-overview.html).

## Supported company data

| DATA | IMPORT | EXPORT | SCOPE |
| --- | --- | --- | --- |
| Companies | Yes | Yes | Company code, name, status, and the active flag |
| Company roles | Created | No | The default company role and the predefined company roles that the import job selects, created for every new company |
| Business units | Yes | Yes | Business unit code, name, parent business unit, email, phone, external URL, IBAN, BIC |
| Business unit addresses | Yes | Yes | Address code, country, street, number, addition, zip code, city, comment, as many addresses per business unit as the file has address column groups |
| Address labels | Yes | Yes | Existing label names per address |

## Import file structure

To check the expected file structure, download the template of the import job or export the existing business units. The exported file uses the same structure as the import file and lists parent business units before their children, so it imports back unchanged, as long as every company, business unit, and address has a code.

Each CSV row describes one business unit. A row with a new *Company Code* creates the company, a row with a new *Business Unit Code* creates the business unit, and a row with an existing code updates it. Codes match regardless of case: a code that differs from a stored code, or from a code of an earlier row of the file, only in case is rejected, and the error names the spelling to use. For example, when the shop has the business unit `nordwind-hq`, a row with `NORDWIND-HQ` is rejected and does not create a second business unit.

An empty cell clears the value of an optional field. A required field cannot be emptied: the row is rejected, as the Back Office rejects the form. To keep the current value of a field, remove its column from the file. When the same company appears in several rows of a file, every row is applied in file order and the last row wins, so every row of a company repeats its status and active flag.

<div class="width-100">

| COLUMN | RULE |
| --- | --- |
| *Company Code* | Required. Creates the company or updates it. |
| *Company Name* | Required for a new company. At most 100 characters. |
| *Company Status* | `pending`, `approved`, or `denied`. Cannot be empty. A new company created from a file without the column gets `pending`. |
| *Active* | `yes` or `no`. Cannot be empty. A new company created from a file without the column is inactive. |
| *Business Unit Code* | Required. Creates the business unit or updates it. A business unit belongs to one company and cannot move to another one. |
| *Business Unit Name* | Required for a new business unit. At most 100 characters. |
| *Parent Business Unit Code* | A business unit of the same company that exists in the shop or in an earlier row of the file. An empty cell removes the parent. When the stored parent has no code, for example because it was created in the Back Office, an empty cell is rejected and the parent stays. To keep such a parent, remove the column from the file. |
| *Email* | A valid email address. |
| *Phone* | At most 255 characters, as in the Back Office. |
| *External URL* | A valid URL. |
| *IBAN*, *BIC* | At most 100 characters each. |
| *Address Code ({n})* | Required for every address group that has a value. An address belongs to one company. A code without the other address cells links an existing address of the company to the business unit. |
| *Address Country ({n})*, *Address Street ({n})*, *Address Zip Code ({n})*, *Address City ({n})* | Required for a new address and cannot be emptied for an existing one. The country is an ISO-2 code, the zip code has at most 10 characters. |
| *Address Number ({n})*, *Address Addition ({n})*, *Address Comment ({n})* | Optional. |
| *Address Labels ({n})* | Optional. The names of existing address labels, separated by `;`. The labels of the file replace the labels of the address, and an empty cell removes them, as in the Back Office. Labels and address values belong to the address: when several rows name the same address, the last row wins, so repeat the labels in every row that names a shared address. |

</div>

A row links every address of its address groups to the business unit. The import never unlinks an address from a business unit and never deletes an address. A row whose address cells are all empty links nothing, so a business unit without addresses can be imported, as the Back Office allows it.

The following file creates a company with a headquarters and a sales business unit that shares the Berlin address of the headquarters:

```csv
Company Code,Company Name,Company Status,Active,Business Unit Code,Business Unit Name,Parent Business Unit Code,Address Code (1),Address Country (1),Address Street (1),Address Zip Code (1),Address City (1),Address Labels (1)
nordwind,Nordwind GmbH,approved,yes,nordwind-hq,Nordwind Headquarters,,nordwind-berlin,DE,Torstraße 1,10119,Berlin,contact person
nordwind,Nordwind GmbH,approved,yes,nordwind-sales,Nordwind Sales,nordwind-hq,nordwind-berlin,,,,,contact person
```

The label `contact person` exists in the demo data. Labels are created by the `company-unit-address-label` data import; the **Labels** column under **Customers&nbsp;> Company Unit Addresses** shows the labels of every address.

## Row and file errors

A rejected row gets one error per problem, all with its row number, and is counted as failed once. Nothing is written for it, and the other rows of the batch are imported. A row is rejected when:

- the company code or the business unit code is empty, or longer than 255 characters.
- a company, business unit, parent, or address code differs from a stored code, or from a code of an earlier row, only in case.
- a new company or a new business unit has no name, a name is emptied, or a name is longer than 100 characters.
- the company status or the active flag is empty or has an unknown value.
- the business unit belongs to another company.
- the parent business unit does not exist in the shop or above in the file, belongs to another company, or is the business unit itself or one of its descendants, which would create a cycle.
- the parent cell is empty while the stored parent of the business unit has no code.
- the email or the external URL is invalid, or the phone, IBAN, BIC, email, or URL is too long.
- an address group has values but no code, the address belongs to another company, or a code without the other address cells names an address that does not exist in the company.
- a new address misses its country, street, zip code, or city, an existing address gets one of them emptied, the country is unknown, or a value is too long.
- the labels of an address name a label that does not exist.

The header of the file is validated once before the first batch, as for every Data Exchange job type: a missing *Company Code* or *Business Unit Code* column rejects the whole file, with one error per header problem in the run details.

## Import steps

The job type runs three steps per batch of rows. The validation step applies the rules above and keeps the rejected rows from the other steps. The company and business unit step writes the company of each row and then the business unit, directly and without the company facades, as the company data import of a deployment does. A new company gets the default company role and the roles that the job selects, with their permissions, so the roles do not depend on the Back Office plugins of the company form. For details, see [Company roles of new companies](#company-roles-of-new-companies). The address step then writes the addresses, links them to the business unit, and sets their labels.

The Back Office plugins of the company form do not run: no default business unit is created for a new company, and no email is sent when the status of a company changes. The step collects the `Entity.spy_company.create` and `Entity.spy_company.update` events of the companies it creates or changes, and the engine triggers them after the batch.

## Company roles of new companies

A new company gets the same predefined company roles with the same permissions as a company created in the Back Office: the roles of `CompanyRoleConfig::getPredefinedCompanyRoles()`. A project can define other roles for imported companies in `CustomerExperienceManagementConfig::getPredefinedCompanyRoles()`.

Every new company always gets the default role, *Administrator* by default, as a company created in the Back Office does. So a company user that is created without a role gets the default role.

When you create an import job of this type, the **Options** tab shows the **Company Roles and Permissions** section. In **Roles to create for new companies**, select the roles that the job creates for every new company. All roles are selected by default. The default role is selected and disabled, so it can't be cleared. To create only the default role, as a company in the Back Office after you delete its other roles, clear all other roles. The selection is stored on the job and can't be changed afterward. The job page and the run details show the default role and the selected roles.

The selection applies only to companies that the job creates. Existing companies keep their roles, even when a file updates them.

A job without the option, such as a job created before the option existed or a job of `import_job.csv` without a `configuration` value, creates all predefined roles, including the roles added later. When a selected role is renamed or removed in the configuration, the job skips it and shows it as *no longer available* on the job page. New companies still get the default role.

## Export

The export writes one row per business unit of the shop, parents before their children, with the columns of the job's schema: the company of the business unit, the code of its parent, its contact data, and its addresses with their labels. The exported file can be imported again without errors and without changes, as long as every company, business unit, and address has a code.

The Back Office does not show or set the codes of companies, business units, and addresses, so the ones created in the Back Office or on the Storefront are exported with empty codes. When such a file is imported again, the following rows are rejected, and the other rows are imported: every row of a company without a code, the row of a business unit without a code and the rows of its direct child business units, whose *Parent Business Unit Code* is empty, and every row that lists an address without a code. Entities are matched by code only: a code entered into an empty code cell creates a new company, business unit, or address instead of updating the existing one.

{% info_block infoBox "Known limitation" %}

Codes that differ only in accents, such as `muller` and `müller`, are not recognized as the same code. On MySQL and MariaDB, whose code columns treat them as equal, such a code fails the run instead of the row. The glossary import has the same limitation.

{% endinfo_block %}

## Placeholders in the company business unit schema

The values come from `CompanyBusinessUnitPlaceholderProvider` of the `CustomerExperienceManagement` module and reflect the data of the shop at the time the template or the export is generated.

<div class="width-100">

| COLUMN PATTERN | PLACEHOLDER VALUES |
| --- | --- |
| `Address Code ({n})`, `Address Country ({n})`, `Address Street ({n})`, `Address Number ({n})`, `Address Addition ({n})`, `Address Zip Code ({n})`, `Address City ({n})`, `Address Comment ({n})`, `Address Labels ({n})` | `{n}`: `1` up to the largest number of addresses a business unit has in the shop. An import file can use any whole number. |

</div>

## Related Developer documents

| INSTALLATION GUIDES | TUTORIALS AND HOWTOS |
| --- | --- |
| [Install the Back Office Company Business Unit CSV Import and Export feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-back-office-company-business-unit-csv-import-and-export-feature.html) | [Add a custom data type to Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/tutorials-and-howtos/add-a-custom-data-type-to-data-exchange-jobs.html) |
| [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html) | |
