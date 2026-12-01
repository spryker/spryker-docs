---
title: Install the Back Office Company Business Unit CSV Import and Export feature
description: Learn how to install the Back Office Company Business Unit CSV Import and Export feature into your Spryker project.
last_updated: Dec 1, 2026
template: feature-integration-guide-template
---

The Back Office Company Business Unit CSV Import and Export feature is the company data type of the [Data Exchange Jobs](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/data-exchange-jobs-feature-overview.html) feature. The engine that stores jobs and runs, processes files, and provides the Back Office **Import & Export** pages is installed separately. This document installs the company business unit plugin on top of it. The plugin ships with the `CustomerExperienceManagement` module.

## Prerequisites

Install the required features:

| NAME | VERSION | REQUIRED |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | Required |
| Data Exchange Jobs | {{page.release_tag}} | Required |
| Company Account | {{page.release_tag}} | Required |

For the Data Exchange Jobs feature, see [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html). The plugin writes the company, business unit, address, and address label tables directly, so no plugin of the company forms is needed for it. The tables and the Back Office pages come from [Install the Company Account feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-company-account-feature.html).

## Install feature core

### 1) Install the required modules

```bash
composer require spryker-feature/customer-experience-management:"{{page.release_tag}}" --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| CustomerExperienceManagement | vendor/spryker-feature/customer-experience-management |

{% endinfo_block %}

### 2) Set up configuration

A new company gets the company roles that `CustomerExperienceManagementConfig::getPredefinedCompanyRoles()` returns. By default, this is the default role `Administrator` without permissions, as in `CompanyRoleConfig::getPredefinedCompanyRoles()` of the `CompanyRole` module. A permission key that is not registered in the shop is skipped. When the project defines more predefined roles for the Back Office, define the same roles for the import:

**src/Pyz/Zed/CustomerExperienceManagement/CustomerExperienceManagementConfig.php**

```php
<?php

namespace Pyz\Zed\CustomerExperienceManagement;

use Generated\Shared\Transfer\CompanyRoleTransfer;
use Spryker\Shared\CompanyUser\Plugin\AddCompanyUserPermissionPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\CustomerExperienceManagementConfig as SprykerFeatureCustomerExperienceManagementConfig;
use SprykerShop\Shared\CartPage\Plugin\AddCartItemPermissionPlugin;

class CustomerExperienceManagementConfig extends SprykerFeatureCustomerExperienceManagementConfig
{
    protected const string BUYER_ROLE_NAME = 'Buyer';

    /**
     * @return array<string>
     */
    public function getAdminRolePermissionKeys(): array
    {
        return [
            AddCompanyUserPermissionPlugin::KEY,
        ];
    }

    /**
     * @return array<\Generated\Shared\Transfer\CompanyRoleTransfer>
     */
    public function getPredefinedCompanyRoles(): array
    {
        $companyRoleTransfers = parent::getPredefinedCompanyRoles();
        $companyRoleTransfers[] = (new CompanyRoleTransfer())
            ->setName(static::BUYER_ROLE_NAME)
            ->setPermissionCollection($this->createPermissionCollectionFromPermissionKeys([AddCartItemPermissionPlugin::KEY]));

        return $companyRoleTransfers;
    }
}
```

{% info_block warningBox "Verification" %}

Import a file with a new company and make sure that, in the Back Office, **Customers&nbsp;> Company Roles** lists the configured roles for the company.

{% endinfo_block %}

### 3) Set up database schema

The import matches companies, business units, and addresses by the `key` columns of their tables, shown as *Code* columns in the file. The `CustomerExperienceManagement` module declares these columns in its own schema files, so the feature does not depend on the data import modules for them.

Apply the database changes and generate the entity changes:

```bash
console propel:install
```

{% info_block warningBox "Verification" %}

Make sure the following columns and indexes exist in the database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_company.key | column | created |
| spy_company-index-key | index | created |
| spy_company_business_unit.key | column | created |
| spy_company_business_unit-unique-key | index | created |
| spy_company_unit_address.key | column | created |
| spy_company_unit_address-unique-key | index | created |

{% endinfo_block %}

### 4) Set up transfer objects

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

### 5) Register the company business unit schema plugin

The engine learns about the *company-business-unit-csv-import* job type from the schema plugin registered in the `DataExchange` dependency provider. Without this registration, the type is not offered when creating an import job and the export page does not list its jobs.

<div class="width-100">

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CompanyBusinessUnitCsvSchemaPlugin | Provides the *company-business-unit-csv-import* job type: its column schema with one column group per address number, the import steps, the export steps, and the placeholder values. One row per business unit. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataExchange |

</div>

**src/Pyz/Zed/DataExchange/DataExchangeDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataExchange;

use Spryker\Zed\DataExchange\DataExchangeDependencyProvider as SprykerDataExchangeDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataExchange\CompanyBusinessUnitCsvSchemaPlugin;

class DataExchangeDependencyProvider extends SprykerDataExchangeDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ImportSchemaPluginInterface>
     */
    protected function getImportSchemaPlugins(): array
    {
        return [
            new CompanyBusinessUnitCsvSchemaPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\DataExchangeExtension\Dependency\Plugin\ExportSchemaPluginInterface>
     */
    protected function getExportSchemaPlugins(): array
    {
        return [
            new CompanyBusinessUnitCsvSchemaPlugin(),
        ];
    }
}
```

If the Data Exchange Jobs feature is installed with its installer plugin, `console setup:init-db` creates an import job for the new type. See [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#5-register-the-installer-plugin). In a project that seeds its import jobs from `import_job.csv`, add a row with the `company-business-unit-csv-import` type.

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and click **Create Import Job**. Make sure that **company-business-unit-csv-import** is offered in the **Type** field.

Create a job with the *company-business-unit-csv-import* type, download its template, and make sure that the header row contains *Company Code*, *Company Name*, *Company Status*, *Company Is Active*, *Business Unit Code*, *Business Unit Name*, *Parent Business Unit Code*, *Email*, *Phone*, *External URL*, *IBAN*, *BIC*, and the *Address … (1)* columns.

Import a CSV file with a company, a parent business unit, and a child business unit that names the parent, and verify the following:

- The company appears under **Customers&nbsp;> Companies** and both business units under **Customers&nbsp;> Company Units**, with the child under its parent.
- The addresses of the file appear under **Customers&nbsp;> Company Unit Addresses** with their labels.
- A row with an empty *Company Status* is reported as an error, and the other rows are imported.
- A row whose *Business Unit Code* differs from an existing code only in case is reported as an error that names the stored spelling.
- An export of the imported business units imports back without errors.

{% endinfo_block %}
