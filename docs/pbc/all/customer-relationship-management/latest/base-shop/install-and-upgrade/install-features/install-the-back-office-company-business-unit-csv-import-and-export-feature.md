---
title: Install the Back Office Company Business Unit CSV Import and Export feature
description: Learn how to install the Back Office Company Business Unit CSV Import and Export feature into your Spryker project.
last_updated: Dec 15, 2026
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

A new company gets the predefined company roles that `CompanyRoleFacade::getPredefinedCompanyRoles()` returns, which are the roles of `CompanyRoleConfig::getPredefinedCompanyRoles()`. These are the same roles with the same permissions that a company created in the Back Office gets, so no configuration is needed for them. A permission key that is not registered in the shop is skipped.

Every new company gets the default role, the role with `isDefault`. Each import job chooses which of the other roles it creates for new companies in the **Company Roles and Permissions** section of its **Options** tab. A job created without this option, for example a job of `import_job.csv` without a `configuration` value, creates all predefined roles.

{% info_block warningBox "Upgrading from version 4.*" %}

In version 5.0.0, `parent::getPredefinedCompanyRoles()` returns no roles, and `getAdminRolePermissionKeys()` was removed. If your project overrides these methods in `CustomerExperienceManagementConfig`, as the previous version of this guide showed, remove both overrides. Imported companies then get the roles of `CompanyRoleConfig::getPredefinedCompanyRoles()`. If you keep an override of `getPredefinedCompanyRoles()`, return all roles from it, including one role with `isDefault`, because the import creates only the roles it returns.

{% endinfo_block %}

Only when imported companies need other roles than companies created in the Back Office, override `getPredefinedCompanyRoles()`. When it returns at least one role, the import uses these roles instead of the roles of the `CompanyRole` module. Keep one role with `isDefault`, otherwise new companies get no default role:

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
    /**
     * @return array<\Generated\Shared\Transfer\CompanyRoleTransfer>
     */
    public function getPredefinedCompanyRoles(): array
    {
        return [
            (new CompanyRoleTransfer())
                ->setName('Administrator')
                ->setIsDefault(true)
                ->setPermissionCollection($this->createPermissionCollectionFromPermissionKeys([AddCompanyUserPermissionPlugin::KEY])),
            (new CompanyRoleTransfer())
                ->setName('Buyer')
                ->setPermissionCollection($this->createPermissionCollectionFromPermissionKeys([AddCartItemPermissionPlugin::KEY])),
        ];
    }
}
```

{% info_block warningBox "Verification" %}

After you complete [Register the company business unit schema plugin](#register-the-company-business-unit-schema-plugin), check the roles:

1. In the Back Office, go to **Import&nbsp;& Export&nbsp;> Import** and click **Create Import Job**.
2. Select the *company-business-unit-csv-import* type and open the **Options** tab.
    Make sure that **Roles to create for new companies** lists the predefined company roles, all of them selected, and that the default role can't be cleared.
3. Create the job and import a file with a new company.
    Make sure that, in **Customers&nbsp;> Company Roles**, the company has the default role and the selected roles.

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
| DataExchangeStepConfigurationCollection | class | created | src/Generated/Shared/Transfer/DataExchangeStepConfigurationCollectionTransfer |
| DataExchangeStepConfiguration | class | created | src/Generated/Shared/Transfer/DataExchangeStepConfigurationTransfer |
| DataExchangeStepConfigurationOption | class | created | src/Generated/Shared/Transfer/DataExchangeStepConfigurationOptionTransfer |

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

To ship an import job of the new type with the project, add a row with the `company-business-unit-csv-import` type to `data/import/common/common/import_job.csv` and run `console data:import:import-job`. See [Install the Data Exchange Jobs feature](/docs/pbc/all/data-exchange/latest/data-exchange-jobs/install/install-the-data-exchange-jobs-feature.html#import-data).

{% info_block warningBox "Verification" %}

Log in to the Back Office, go to **Import & Export&nbsp;> Import**, and click **Create Import Job**. Make sure that **company-business-unit-csv-import** is offered in the **Type** field.

Create a job with the *company-business-unit-csv-import* type, download its template, and make sure that the header row contains *Company Code*, *Company Name*, *Company Status*, *Active*, *Business Unit Code*, *Business Unit Name*, *Parent Business Unit Code*, *Email*, *Phone*, *External URL*, *IBAN*, *BIC*, and the *Address … (1)* columns.

Import a CSV file with a company, a parent business unit, and a child business unit that names the parent, and verify the following:

- The company appears under **Customers&nbsp;> Companies** and both business units under **Customers&nbsp;> Company Units**, with the child under its parent.
- The addresses of the file appear under **Customers&nbsp;> Company Unit Addresses** with their labels.
- A row with an empty *Company Status* is reported as an error, and the other rows are imported.
- A row whose *Business Unit Code* differs from an existing code only in case is reported as an error that names the stored spelling.
- An export of the imported business units imports back without errors.

{% endinfo_block %}
