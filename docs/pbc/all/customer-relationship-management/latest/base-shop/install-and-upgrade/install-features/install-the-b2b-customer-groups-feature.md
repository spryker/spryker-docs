---
title: Install the B2B Customer Groups feature
description: Learn how to let customer groups hold companies and business units, and how to import customer groups and their memberships in your Spryker project.
last_updated: Dec 8, 2026
template: feature-integration-guide-template
related:
  - title: Customer Groups overview
    link: docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html
  - title: Manage customer groups
    link: docs/pbc/all/customer-relationship-management/latest/base-shop/manage-in-the-back-office/manage-customer-groups.html
  - title: "Backend API: Manage companies and business units of customer groups"
    link: docs/pbc/all/customer-relationship-management/latest/base-shop/manage-using-glue-api/customers/backend-api-manage-companies-and-business-units-of-customer-groups.html
---

This document describes how to install the B2B Customer Groups feature. The feature lets a customer group hold companies and business units in addition to customers. It adds the following:

- The **Companies** and **Business Units** tabs on the Back Office pages that create and edit a customer group, and the matching panels on the page that shows a customer group.
- A filter on the Back Office **Customer Groups** page that lists only the groups a specific customer, company, or business unit is assigned to.
- Two Backend API resources that list, add, replace, and remove the companies and business units of a customer group, and filters of the `customer-groups` resource by customer, company, and business unit.
- Four data importers that create customer groups and assign companies, business units, and customers to them.
- Optional: The `customer-group` discount condition that also matches the customer groups of the customer's company and business units.
- Optionally, product lists per customer group: the **Manage Relations** tab, which assigns product lists to a customer group, and the Storefront behavior that applies them to the buyers of the group. See [Install product lists per customer group](#install-product-lists-per-customer-group).

Except for the optional `customer-group` discount condition and product lists, rules that target a customer group evaluate only its customers: company and business unit memberships do not affect them. For how the memberships behave, see [Customer Groups overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html).

## Prerequisites

Install the required features:

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| Spryker Core | {{page.release_tag}} | [Install the Spryker Core feature](/docs/pbc/all/miscellaneous/latest/install-and-upgrade/install-features/install-the-spryker-core-feature.html) |
| Customer Account Management | {{page.release_tag}} | [Install the Customer Account Management feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-customer-account-management-feature.html) |
| Company Account | {{page.release_tag}} | [Install the Company Account feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-company-account-feature.html) |
| Product Lists | {{page.release_tag}} | [Install the Product Lists feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-lists-feature.html). The feature package depends on the `ProductList` module and creates a table that refers to product lists, even if you do not [install product lists per customer group](#install-product-lists-per-customer-group). |
| API Platform | — | [Enable API Platform](/docs/integrations/spryker-api/api-platform/enablement.html). Required only for the Backend API resources in [Set up the Backend API](#set-up-the-backend-api). |

## Install feature core

### 1) Install the required modules

Install the feature using Composer:

```bash
composer require spryker-feature/customer-experience-management --update-with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following modules have been installed:

| MODULE | EXPECTED DIRECTORY |
| --- | --- |
| CustomerExperienceManagement | vendor/spryker-feature/customer-experience-management |
| CustomerGroup | vendor/spryker/customer-group |
| CustomerGroupExtension | vendor/spryker/customer-group-extension |
| ProductList | vendor/spryker/product-list |
| ProductListExtension | vendor/spryker/product-list-extension |
| ProductListGuiExtension | vendor/spryker/product-list-gui-extension |

{% endinfo_block %}

### 2) Set up the database schema and transfer objects

The feature stores the memberships in two new tables, and the product lists of customer groups in a third one. The third table is used only after you [install product lists per customer group](#install-product-lists-per-customer-group). For the data importers, it also declares the `key` columns of `spy_company` and `spy_company_business_unit`, which the company and business unit data importers already add in most projects, and a unique key on the business unit key.

{% info_block warningBox "Check business unit keys for duplicates" %}

If your project does not use the `spryker/company-business-unit-data-import` module, two business units can share a key, and the unique key on `spy_company_business_unit.key` cannot be created. Before you apply the schema, run the following query and make every key it returns unique:

```sql
SELECT unit.key, COUNT(*) FROM spy_company_business_unit unit WHERE unit.key IS NOT NULL GROUP BY unit.key HAVING COUNT(*) > 1;
```

{% endinfo_block %}

Apply the database schema changes and generate the transfer objects:

```bash
docker/sdk console propel:install
docker/sdk console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the following changes have been applied in the database:

| DATABASE ENTITY | TYPE | EVENT |
| --- | --- | --- |
| spy_customer_group_to_company | table | created |
| spy_customer_group_to_company_business_unit | table | created |
| spy_customer_group_to_product_list | table | created |
| index-spy_company_user-fk_company | index | created |
| index-spy_company_user-fk_company_business_unit | index | created |
| spy_company.key | column | created if it did not exist |
| spy_company-index-key | index | created |
| spy_company_business_unit.key | column | created if it did not exist |
| spy_company_business_unit-unique-key | unique index | created if it did not exist |
| spy_customer_group_to_customer-fk_customer | index | created |

Make sure the following changes have been applied in transfer objects:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| CustomerGroupToCompanyAssignment | class | created | src/Generated/Shared/Transfer/CustomerGroupToCompanyAssignmentTransfer |
| CustomerGroupToCompanyBusinessUnitAssignment | class | created | src/Generated/Shared/Transfer/CustomerGroupToCompanyBusinessUnitAssignmentTransfer |
| CustomerGroup.companyAssignment | property | created | src/Generated/Shared/Transfer/CustomerGroupTransfer |
| CustomerGroup.companyBusinessUnitAssignment | property | created | src/Generated/Shared/Transfer/CustomerGroupTransfer |
| CustomerGroupCompanyCriteria | class | created | src/Generated/Shared/Transfer/CustomerGroupCompanyCriteriaTransfer |
| CustomerGroupCompanyCollection | class | created | src/Generated/Shared/Transfer/CustomerGroupCompanyCollectionTransfer |
| CustomerGroupCompanyBusinessUnitCriteria | class | created | src/Generated/Shared/Transfer/CustomerGroupCompanyBusinessUnitCriteriaTransfer |
| CustomerGroupCompanyBusinessUnitCollection | class | created | src/Generated/Shared/Transfer/CustomerGroupCompanyBusinessUnitCollectionTransfer |

{% endinfo_block %}

The two `spy_company_user` indexes back the **Customers** column of the Back Office tables, which counts the company users of each company and business unit. They have the same names as the indexes that the index generator creates, so a project that already has them does not get duplicates.

### 3) Add Zed translations

Generate a new translation cache for Zed:

```bash
docker/sdk console translator:generate-cache
```

### 4) Set up behavior

The customer group pages and the customer group save run plugin stacks of the `CustomerGroup` module. Register the following plugins to add the **Companies** and **Business Units** tabs, save their selections, and show the memberships on the page that displays a customer group:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CompanyCustomerGroupFormTabExpanderPlugin | Adds the **Companies** tab to the pages that create and edit a customer group. | `CompanyCustomerGroupFormExpanderPlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyBusinessUnitCustomerGroupFormTabExpanderPlugin | Adds the **Business Units** tab to the pages that create and edit a customer group. | `CompanyBusinessUnitCustomerGroupFormExpanderPlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyCustomerGroupFormExpanderPlugin | Adds the fields that carry the companies selected to be assigned and de-assigned, and validates them on save. | `CompanyCustomerGroupPostSavePlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyBusinessUnitCustomerGroupFormExpanderPlugin | Adds the fields that carry the business units selected to be assigned and de-assigned, and validates them on save. | `CompanyBusinessUnitCustomerGroupPostSavePlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyCustomerGroupPostSavePlugin | Saves the company memberships of a customer group in the transaction of the customer group save. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyBusinessUnitCustomerGroupPostSavePlugin | Saves the business unit memberships of a customer group in the transaction of the customer group save. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyCustomerGroupViewExpanderPlugin | Adds the **Companies** panel to the page that shows a customer group. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyBusinessUnitCustomerGroupViewExpanderPlugin | Adds the **Business Units** panel to the page that shows a customer group. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |

**src/Pyz/Zed/CustomerGroup/CustomerGroupDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\CustomerGroup;

use Spryker\Zed\CustomerGroup\CustomerGroupDependencyProvider as SprykerCustomerGroupDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupFormExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupFormTabExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupPostSavePlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupViewExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupFormExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupFormTabExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupPostSavePlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupViewExpanderPlugin;

class CustomerGroupDependencyProvider extends SprykerCustomerGroupDependencyProvider
{
    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupPostSavePluginInterface>
     */
    protected function getCustomerGroupPostSavePlugins(): array
    {
        return [
            new CompanyCustomerGroupPostSavePlugin(),
            new CompanyBusinessUnitCustomerGroupPostSavePlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupFormTabExpanderPluginInterface>
     */
    protected function getCustomerGroupFormTabExpanderPlugins(): array
    {
        return [
            new CompanyCustomerGroupFormTabExpanderPlugin(),
            new CompanyBusinessUnitCustomerGroupFormTabExpanderPlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupFormExpanderPluginInterface>
     */
    protected function getCustomerGroupFormExpanderPlugins(): array
    {
        return [
            new CompanyCustomerGroupFormExpanderPlugin(),
            new CompanyBusinessUnitCustomerGroupFormExpanderPlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupViewExpanderPluginInterface>
     */
    protected function getCustomerGroupViewExpanderPlugins(): array
    {
        return [
            new CompanyCustomerGroupViewExpanderPlugin(),
            new CompanyBusinessUnitCustomerGroupViewExpanderPlugin(),
        ];
    }
}
```

Register the tab, form, and post-save plugins of a company or business unit together:

- A tab plugin without its form plugin breaks the page, because the tab renders the fields that the form plugin adds.
- A form plugin without its post-save plugin accepts selections that are never saved.

The view plugins are independent of the others. Without them, the page that shows a customer group displays only the **General Information** and **Customers** panels.

{% info_block warningBox "Verification" %}

1. In the Back Office, go to **Customers&nbsp;<span aria-label="and then">></span> Customer Groups** and click **Add Customer Group**. Make sure the **Companies** and **Business Units** tabs are displayed after the **Customers** tab.
2. Enter a name, select a company on the **Companies** tab and a business unit on the **Business Units** tab, and click **Save**.
3. On the **Customer Groups** page, click **View** next to the group. Make sure the **Companies** and **Business Units** panels list the company and the business unit.
4. Go back to the **Customer Groups** page and click **Edit** next to the group. Make sure the company and the business unit are listed in the assigned tables and are missing from the available tables.

{% endinfo_block %}

#### Filter the customer group list by assignment

In a project with many customer groups, finding the groups of one customer, company, or business unit requires opening every group. To add an **Assignment type** and **Assigned to** filter to the **Customer Groups** page, register the following plugins.

The plugins require a version of `spryker-feature/customer-experience-management` that requires `spryker/customer-group` 2.16.0 or later. The suggest actions of the filter require `spryker/customer` 7.91.0 or later and `spryker/company-business-unit-gui` 2.17.0 or later, which this version of the feature package installs. If you installed the feature earlier, update it:

```bash
composer require spryker-feature/customer-experience-management --update-with-dependencies
```

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerCustomerGroupAssignmentFilterPlugin | Adds the **Customer** option to the **Assignment type** filter. Narrows the list to the groups the customer is assigned to directly. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyCustomerGroupAssignmentFilterPlugin | Adds the **Company** option to the **Assignment type** filter. | `CompanyCustomerGroupQueryExpanderPlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyBusinessUnitCustomerGroupAssignmentFilterPlugin | Adds the **Business Unit** option to the **Assignment type** filter. | `CompanyBusinessUnitCustomerGroupQueryExpanderPlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyCustomerGroupQueryExpanderPlugin | Narrows the customer group list and the `customer-groups` Backend API resource to the groups the given companies are assigned to. Does not include the groups of their business units. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CompanyBusinessUnitCustomerGroupQueryExpanderPlugin | Narrows the customer group list and the `customer-groups` Backend API resource to the groups the given business units are assigned to. Does not include the groups of their company or parent business units. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |

**src/Pyz/Zed/CustomerGroup/CustomerGroupDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\CustomerGroup;

use Spryker\Zed\CustomerGroup\CustomerGroupDependencyProvider as SprykerCustomerGroupDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupAssignmentFilterPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupQueryExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupAssignmentFilterPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupQueryExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CustomerCustomerGroupAssignmentFilterPlugin;

class CustomerGroupDependencyProvider extends SprykerCustomerGroupDependencyProvider
{
    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupAssignmentFilterPluginInterface>
     */
    protected function getCustomerGroupAssignmentFilterPlugins(): array
    {
        return [
            new CustomerCustomerGroupAssignmentFilterPlugin(),
            new CompanyCustomerGroupAssignmentFilterPlugin(),
            new CompanyBusinessUnitCustomerGroupAssignmentFilterPlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupQueryExpanderPluginInterface>
     */
    protected function getCustomerGroupQueryExpanderPlugins(): array
    {
        return [
            new CompanyCustomerGroupQueryExpanderPlugin(),
            new CompanyBusinessUnitCustomerGroupQueryExpanderPlugin(),
        ];
    }
}
```

The two plugin stacks depend on each other as follows:

- If no assignment filter plugin is registered, the **Customer Groups** page shows no filter.
- An assignment filter plugin for companies or business units without its query expander plugin does not narrow the list: the page shows every group.
- A query expander plugin works without the assignment filter plugins. The `companyUuid` and `companyBusinessUnitUuid` filters of the `customer-groups` Backend API resource need only the query expander plugins.

The filter needs the `spryker-zed-customer-group-main.js` Back Office script, which you build in [Build Zed UI frontend](#build-zed-ui-frontend).

{% info_block warningBox "Verification" %}

1. In the Back Office, go to **Customers&nbsp;<span aria-label="and then">></span> Customer Groups**. Make sure the **Assignment type** and **Assigned to** fields are displayed above the table.
2. For **Assignment type**, select **Business Unit**. In **Assigned to**, enter at least three characters of the name of the business unit you assigned in the previous verification, and select it.
3. Click **Apply filters**. Make sure the table lists only the customer groups the business unit is assigned to.

{% endinfo_block %}

To add another kind of filter, implement `Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupQueryExpanderPluginInterface` for the condition and `Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupAssignmentFilterPluginInterface` for the filter option. The query expander plugins apply to both the Back Office list and `CustomerGroupFacade::getCustomerGroupCollection()`, so they also apply to the Backend API.

#### Grant access to restricted Back Office roles

The tables of the new tabs and panels load their rows from the `customer-experience-management` module, not from `customer-group`. A Back Office role that has access to every module, such as the root role, needs no changes. A role with restricted access rules shows empty tables until you allow the following:

| BUNDLE | CONTROLLER | ACTIONS |
| --- | --- | --- |
| customer-experience-management | available-company-table | selectable-table |
| customer-experience-management | assigned-company-table | selectable-table, table |
| customer-experience-management | available-company-business-unit-table | selectable-table |
| customer-experience-management | assigned-company-business-unit-table | selectable-table, table |

The **Edit** buttons of the **Companies** and **Business Units** panels open the edit pages of the company and the business unit, so the role also needs access to `company-gui/edit-company/index` and `company-business-unit-gui/edit-company-business-unit`. To add rules to a role, see [Edit user roles](/docs/pbc/all/user-management/latest/base-shop/manage-in-the-back-office/manage-user-roles/edit-user-roles.html).

The **Assigned to** field of the customer group list filter loads its suggestions from the following Back Office actions. A role needs access to the action of every assignment type it filters by. Without it, the field suggests nothing for that type.

| ASSIGNMENT TYPE | BUNDLE | CONTROLLER | ACTION |
| --- | --- | --- | --- |
| Customer | customer | suggest | index |
| Company | company-gui | suggest | index |
| Business Unit | company-business-unit-gui | suggest | all-companies |

If your project uses [Persistence ACL](/docs/pbc/all/user-management/latest/marketplace/persistence-acl-feature-overview/persistence-acl-feature-configuration.html) for Back Office users, also allow the `SpyCustomerGroupToCompany` and `SpyCustomerGroupToCompanyBusinessUnit` entities.

#### Optional: Reopen the edit page after a save

By default, saving a customer group on its edit page opens the page that shows the group. To reopen the edit page instead, on the tab that was open when the form was submitted, enable the following setting:

**src/Pyz/Zed/CustomerGroup/CustomerGroupConfig.php**

```php
<?php

namespace Pyz\Zed\CustomerGroup;

use Spryker\Zed\CustomerGroup\CustomerGroupConfig as SprykerCustomerGroupConfig;

class CustomerGroupConfig extends SprykerCustomerGroupConfig
{
    public function isRedirectToEditPageAfterUpdateEnabled(): bool
    {
        return true;
    }
}
```

This setting affects only the edit page. Saving a new customer group always opens the **Customer Groups** page.

#### Optional: Change the order of the tabs

By default, the pages that create and edit a customer group render the **General Information**, **Customers**, **Companies**, and **Business Units** tabs, and the page that shows a customer group renders its panels in the same order. To use another order on all three pages, list the tab names. Tabs that you do not list follow the listed ones, and the first listed tab opens when the page loads.

**src/Pyz/Zed/CustomerGroup/CustomerGroupConfig.php**

```php
<?php

namespace Pyz\Zed\CustomerGroup;

use Spryker\Zed\CustomerGroup\CustomerGroupConfig as SprykerCustomerGroupConfig;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyBusinessUnitCustomerGroupFormTabExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyCustomerGroupFormTabExpanderPlugin;

class CustomerGroupConfig extends SprykerCustomerGroupConfig
{
    /**
     * @return list<string>
     */
    public function getFormTabOrder(): array
    {
        return [
            static::FORM_TAB_NAME_GENERAL,
            CompanyCustomerGroupFormTabExpanderPlugin::TAB_NAME,
            CompanyBusinessUnitCustomerGroupFormTabExpanderPlugin::TAB_NAME,
            static::FORM_TAB_NAME_CUSTOMER_ASSIGNMENT,
        ];
    }
}
```

{% info_block warningBox "Verification" %}

Open the page that creates a customer group. Make sure the tabs follow the order you configured. Then open the page that shows a customer group, and make sure its panels follow the same order.

{% endinfo_block %}

### 5) Build Zed UI frontend

The feature relies on the Back Office scripts of the `Gui`, `CustomerGroup`, and `Discount` modules. The `Discount` script provides the customer group suggestions of the `customer-group` discount rule field from [Apply customer-group discounts to companies and business units](#optional-apply-customer-group-discounts-to-companies-and-business-units). In the other scripts, the selectable tables of the new tabs restore their selection after a save fails validation, the edit page reopens on the tab that was open, and the **Assigned to** field of the customer group list filter suggests customers, companies, and business units. Rebuild the Back Office assets:

```bash
docker/sdk console frontend:zed:build
```

{% info_block warningBox "Verification" %}

On the page that creates a customer group, enter the name of an existing customer group, select a company on the **Companies** tab, and click **Save**. Make sure the page shows the validation error and the company is still selected on the **Companies** tab.

{% endinfo_block %}

### 6) Set up the Backend API

The `customer-group-companies` and `customer-group-company-business-units` resources are generated by API Platform. They write the memberships through the customer group save, so they rely on the post-save plugins from [Set up behavior](#set-up-behavior): without those plugins, a write answers `204` and changes nothing.

The resource schemas ship inside the installed package, in `vendor/spryker-feature/customer-experience-management/resources/api/backend/`. In `config/GlueBackend/packages/spryker_api_platform.php`, confirm that `apiTypes()` includes `backend`, and leave `sourceDirectories()` unchanged unless your project overrides it. For details, see [Configuration](/docs/integrations/spryker-api/api-platform/configuration.html).

Generate the API resources, then clear the Glue Backend kernel cache:

```bash
docker/sdk cli "GLUE_APPLICATION=GLUE_BACKEND vendor/bin/glue api:generate"
rm -rf data/cache/GlueBackend/*
```

The `companyUuid` and `companyBusinessUnitUuid` filters of the `customer-groups` resource rely on the query expander plugins from [Filter the customer group list by assignment](#filter-the-customer-group-list-by-assignment). For the filters, see [Backend API: Manage customer groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/manage-using-glue-api/customers/backend-api-manage-customer-groups.html#retrieve-customer-groups).

The resources address a customer group by its UUID. If your project had customer groups before it installed the customer group UUIDs, generate the missing ones as described in [Backend API: Manage customer groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/manage-using-glue-api/customers/backend-api-manage-customer-groups.html#installation).

{% info_block warningBox "Verification" %}

1. Make sure the generated resource classes exist:
    - `src/Generated/Api/Backend/CustomerGroupsCompaniesBackendResource.php`
    - `src/Generated/Api/Backend/CustomerGroupsCompanyBusinessUnitsBackendResource.php`
2. Get an access token as described in [Authenticate as a Back Office user](/docs/pbc/all/identity-access-management/latest/manage-using-glue-api/glue-api-authenticate-as-a-back-office-user.html).
3. Add a company to a customer group:

```bash
curl -X POST "https://glue-backend.mysprykershop.com/customer-groups/{customer_group_uuid}/companies" \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/vnd.api+json" \
  -d '{"data":{"type":"customer-group-companies","attributes":{"companyUuids":["{company_uuid}"]}}}'
```

The request returns `204`.

4. Retrieve the companies of the customer group:

```bash
curl "https://glue-backend.mysprykershop.com/customer-groups/{customer_group_uuid}/companies?include=companies" \
  -H "Authorization: Bearer {access_token}" \
  -H "Accept: application/vnd.api+json"
```

The company is returned in `data` and in `included`. In the Back Office, the **Companies** tab of the customer group lists the company.

{% endinfo_block %}

If the endpoints return `404` while the generated resource classes exist, see [API Platform troubleshooting](/docs/integrations/spryker-api/api-platform/troubleshooting.html).

### 7) Import data

The feature provides four data importers. Use them to load customer groups and their members in bulk, for example, from an ERP export:

| DATA ENTITY | FILE | WHAT IT DOES |
| --- | --- | --- |
| customer-group | [customer_group.csv](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-and-export-data/file-details-customer-group.csv.html) | Creates customer groups and updates their descriptions. |
| customer-group-company | [customer_group_to_company.csv](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-and-export-data/file-details-customer-group-to-company.csv.html) | Assigns companies to customer groups. |
| customer-group-company-business-unit | [customer_group_to_company_business_unit.csv](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-and-export-data/file-details-customer-group-to-company-business-unit.csv.html) | Assigns business units to customer groups. |
| customer-group-customer | [customer_group_to_customer.csv](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-and-export-data/file-details-customer-group-to-customer.csv.html) | Assigns customers to customer groups. |

The membership importers only add memberships: they never remove a membership, and they never create or change a company, business unit, or customer. The file details pages describe the columns and the rows that are rejected.

1. Prepare your data according to your requirements. For example, `data/import/common/common/customer_group_to_company.csv`:

```csv
customer_group_name,company_key
Key Accounts,acme_corporation
Key Accounts,Ottom_ltd
Hospitality,BoB-Hotel-Jim
Hospitality,BoB-Hotel-Mitte
```

2. Register the following plugins to enable data import:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerGroupDataImportPlugin | Imports customer groups. Creates a group when no group has the name, and updates the description otherwise. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport |
| CustomerGroupCompanyDataImportPlugin | Imports the company memberships of customer groups. | The customer groups and the company keys exist. The plugins from [Set up behavior](#set-up-behavior) are registered to show and edit the memberships in the Back Office. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport |
| CustomerGroupCompanyBusinessUnitDataImportPlugin | Imports the business unit memberships of customer groups. | The customer groups and the business unit keys exist. The plugins from [Set up behavior](#set-up-behavior) are registered to show and edit the memberships in the Back Office. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport |
| CustomerGroupCustomerDataImportPlugin | Imports the customer memberships of customer groups. | The customer groups and the customer references exist. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport |

**src/Pyz/Zed/DataImport/DataImportDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataImport;

use Spryker\Zed\DataImport\DataImportDependencyProvider as SprykerDataImportDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport\CustomerGroupCompanyBusinessUnitDataImportPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport\CustomerGroupCompanyDataImportPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport\CustomerGroupCustomerDataImportPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport\CustomerGroupDataImportPlugin;

class DataImportDependencyProvider extends SprykerDataImportDependencyProvider
{
    protected function getDataImporterPlugins(): array
    {
        return [
            new CustomerGroupDataImportPlugin(),
            new CustomerGroupCompanyDataImportPlugin(),
            new CustomerGroupCompanyBusinessUnitDataImportPlugin(),
            new CustomerGroupCustomerDataImportPlugin(),
        ];
    }
}
```

3. Add the four data entities to the data import configuration, after `company-business-unit`, with `customer-group` first. The customer groups, companies, business units, and customers that the membership files refer to must be imported before the membership files.

**data/import/local/full_EU.yml**

```yaml
    - data_entity: company-business-unit
      source: data/import/common/common/company_business_unit.csv
    - data_entity: customer-group
      source: data/import/common/common/customer_group.csv
    - data_entity: customer-group-company
      source: data/import/common/common/customer_group_to_company.csv
    - data_entity: customer-group-company-business-unit
      source: data/import/common/common/customer_group_to_company_business_unit.csv
    - data_entity: customer-group-customer
      source: data/import/common/common/customer_group_to_customer.csv
```

A data entity in the configuration without its registered plugin fails the whole import, so add the entities and the plugins together. Repeat the change for every data import configuration file your project uses.

4. Import data:

```bash
docker/sdk console data:import --config=data/import/local/full_EU.yml customer-group
docker/sdk console data:import --config=data/import/local/full_EU.yml customer-group-company
docker/sdk console data:import --config=data/import/local/full_EU.yml customer-group-company-business-unit
docker/sdk console data:import --config=data/import/local/full_EU.yml customer-group-customer
```

{% info_block warningBox "Verification" %}

1. Make sure each command reports `Import status: Successful`.
2. In the Back Office, go to **Customers&nbsp;<span aria-label="and then">></span> Customer Groups** and open one of the imported groups. Make sure its **Companies**, **Business Units**, and **Customers** panels list the imported memberships.
3. Run the commands again. Make sure they report the same result and add no memberships.

{% endinfo_block %}

A membership row whose customer group, key, or customer reference does not exist is rejected. The other rows are still imported, the run is reported as failed, and the import command exits with code `1`. Because a deployment stops at a failed import, make sure every customer group that a membership file names is in `customer_group.csv` or exists before the import.

### Optional: Apply customer-group discounts to companies and business units

By default, the `customer-group` discount condition matches only the customer groups a customer is assigned to directly. To offer a discount to all users of a B2B company or business unit without assigning each customer to the group individually, let the condition also match the customer groups of the company and business units of the company user the customer currently shops as. A business unit membership also applies to the company users of its child business units. For details, see [Customer groups in discount conditions](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html#customer-groups-in-discount-conditions).

Prerequisites:

- A version of `spryker-feature/customer-experience-management` that provides `CompanyUserCustomerGroupProviderPlugin`. This version requires `spryker/customer-group` 2.16.0 or later and `spryker/customer-group-extension` 1.1.0 or later.
- `spryker/customer-group-discount-connector` 2.3.0 or later and `spryker/discount` 9.58.0 or later. The feature package does not depend on these modules, so update them explicitly.

If needed, update the packages:

```bash
composer require spryker-feature/customer-experience-management spryker/customer-group-discount-connector:"^2.3.0" spryker/discount:"^9.58.0" --update-with-dependencies
```

1. Apply the database schema changes and generate the transfer objects:

    ```bash
    docker/sdk console propel:install
    docker/sdk console transfer:generate
    ```

    `spryker/customer-group` 2.16.0 adds the `spy_customer_group_to_customer-fk_customer` index, which speeds up reading the groups of a customer.

    {% info_block warningBox "Verification" %}

    Make sure the `spy_customer_group_to_customer-fk_customer` index has been created in the database.

    Make sure the following changes have been applied in transfer objects:

    | TRANSFER | TYPE | EVENT | PATH |
    | --- | --- | --- | --- |
    | CustomerGroupCollection | class | created | src/Generated/Shared/Transfer/CustomerGroupCollectionTransfer |
    | CompanyUser | class | created | src/Generated/Shared/Transfer/CompanyUserTransfer |
    | Customer.companyUserTransfer | property | created | src/Generated/Shared/Transfer/CustomerTransfer |
    | DiscountRuleValueValidationResponse | class | created | src/Generated/Shared/Transfer/DiscountRuleValueValidationResponseTransfer |

    {% endinfo_block %}

2. Register the plugins:

    | PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
    | --- | --- | --- | --- |
    | CustomerGroupSuggestDecisionRulePlugin | Handles the `customer-group` discount rule field. Matches the customer groups the customer is assigned to directly and the groups provided by `CustomerGroupProviderPluginInterface` plugins, comparing group names case-insensitively. Suggests customer group names in the Back Office query builder and rejects a discount save if the condition names a customer group that does not exist. | Replaces `CustomerGroupDecisionRulePlugin`. | Spryker\Zed\CustomerGroupDiscountConnector\Communication\Plugin\Discount |
    | CompanyUserCustomerGroupProviderPlugin | Provides the customer groups of the company and business unit of the company user the customer currently shops as, including the parent business units. | | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |

    `CustomerGroupDecisionRulePlugin` of `Spryker\Zed\CustomerGroupDiscountConnector\Communication\Plugin\DecisionRule` is deprecated. It still matches the provided customer groups, but it offers no suggestions and does not validate the condition on save. Both plugins handle the `customer-group` field, so register only `CustomerGroupSuggestDecisionRulePlugin`:

    **src/Pyz/Zed/Discount/DiscountDependencyProvider.php**

    ```php
    <?php

    namespace Pyz\Zed\Discount;

    use Spryker\Zed\CustomerGroupDiscountConnector\Communication\Plugin\Discount\CustomerGroupSuggestDecisionRulePlugin;
    use Spryker\Zed\Discount\DiscountDependencyProvider as SprykerDiscountDependencyProvider;

    class DiscountDependencyProvider extends SprykerDiscountDependencyProvider
    {
        /**
         * @return array<\Spryker\Zed\DiscountExtension\Dependency\Plugin\DecisionRulePluginInterface>
         */
        protected function getDecisionRulePlugins(): array
        {
            return array_merge(parent::getDecisionRulePlugins(), [
                new CustomerGroupSuggestDecisionRulePlugin(),
            ]);
        }
    }
    ```

    The `customer-group` field loads its suggestions from the `customer-group/suggest/index` Back Office action. A restricted Back Office role that manages discounts needs access to this action. For the **Equal**, **Not equal**, **In**, and **Not in** operators, the query builder accepts only a suggested group, so without access, a user can set these operators only in the plain query. Free text is accepted only for the **Contains** and **Doesn't contain** operators.

    **src/Pyz/Zed/CustomerGroup/CustomerGroupDependencyProvider.php**

    ```php
    <?php

    namespace Pyz\Zed\CustomerGroup;

    use Spryker\Zed\CustomerGroup\CustomerGroupDependencyProvider as SprykerCustomerGroupDependencyProvider;
    use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\CompanyUserCustomerGroupProviderPlugin;

    class CustomerGroupDependencyProvider extends SprykerCustomerGroupDependencyProvider
    {
        /**
         * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupProviderPluginInterface>
         */
        protected function getCustomerGroupProviderPlugins(): array
        {
            return [
                new CompanyUserCustomerGroupProviderPlugin(),
            ];
        }
    }
    ```

    To provide customer groups from another source, implement `Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupProviderPluginInterface` and register your plugin in the same stack.

3. The customer group suggestions are part of the query builder script of the `Discount` module. Rebuild the Back Office assets:

    ```bash
    docker/sdk console frontend:zed:build
    ```

    Without the rebuild, the value field of the `customer-group` rule stays a text input.

4. Optional: Apply the negated operators to all customer groups of a customer.

    With company and business unit memberships, a customer often belongs to several customer groups. By default, the **Not equal**, **Not in**, and **Doesn't contain** operators of the `customer-group` condition are met if at least one group of the customer does not match the value. For example, `customer-group != "A"` is met for a customer in the groups *A* and *B*, because the group *B* does not match. To meet these operators only if none of the customer's groups matches the value, override `isNegatedOperatorAppliedToAllCustomerGroups()`:

    **src/Pyz/Zed/CustomerGroupDiscountConnector/CustomerGroupDiscountConnectorConfig.php**

    ```php
    <?php

    namespace Pyz\Zed\CustomerGroupDiscountConnector;

    use Spryker\Zed\CustomerGroupDiscountConnector\CustomerGroupDiscountConnectorConfig as SprykerCustomerGroupDiscountConnectorConfig;

    class CustomerGroupDiscountConnectorConfig extends SprykerCustomerGroupDiscountConnectorConfig
    {
        public function isNegatedOperatorAppliedToAllCustomerGroups(): bool
        {
            return true;
        }
    }
    ```

    | METHOD | DEFAULT | DESCRIPTION |
    | --- | --- | --- |
    | isNegatedOperatorAppliedToAllCustomerGroups() | `false` | `false`: the **Not equal**, **Not in**, and **Doesn't contain** operators are met if at least one group of the customer does not match the value. `true`: they are met only if none of the customer's groups matches the value. |

    The setting applies to all existing discounts at once. Before you enable it, review the discounts whose `customer-group` condition uses one of these operators. In both modes, a customer without groups never meets the condition, with any operator.

{% info_block warningBox "Verification" %}

1. In the Back Office, assign a business unit to a customer group.
2. [Create a discount](/docs/pbc/all/discount-management/latest/base-shop/manage-in-the-back-office/create-discounts.html). On the **Conditions** tab, add a `customer-group` rule with the **Equal** operator, and enter at least two characters of the customer group name in the value field. Make sure the field suggests the customer group, select it, and save the discount.
3. On the Storefront, log in as a company user of a child business unit of the assigned business unit, and add a product to the cart. Make sure the discount is applied.
4. Log in as a company user of the parent business unit of the assigned business unit, and add a product to the cart. Make sure the discount is not applied.
5. In the Back Office, edit the discount. Because the query builder offers only existing groups, click **Plain query**, change the condition to `customer-group = "{NON_EXISTENT_GROUP_NAME}"`, and save the discount. Make sure the save is rejected with the `Could not find "{non_existent_group_name}" for field "customer-group".` error.

{% endinfo_block %}

### Optional: Adjust the limits

The following methods of `SprykerFeature\Zed\CustomerExperienceManagement\CustomerExperienceManagementConfig` set the limits of the feature. To change a limit, override the method in `src/Pyz/Zed/CustomerExperienceManagement/CustomerExperienceManagementConfig.php`.

| METHOD | DEFAULT | DESCRIPTION |
| --- | --- | --- |
| getCustomerGroupAssignmentIdsLimit() | 1000 | Maximum number of companies, business units, or product lists that one Back Office save can select to be assigned or de-assigned in one table. A save with more fails validation. |
| getCustomerGroupRelationChunkSize() | 500 | Number of memberships and product list assignments written in one batch by a customer group save and by the data importers. Lower values make each query smaller at the cost of more queries. |
| getCustomerGroupMembershipCollectionMaxLimit() | 1000 | Maximum number of memberships that one read of the company or business unit memberships returns. |

The suggestions of the customer group list filter and of the `customer-group` discount rule field return at most 20 entries each. To change a limit, override the following methods at the project level:

| CONFIG CLASS | METHOD | DEFAULT | DESCRIPTION |
| --- | --- | --- | --- |
| `Spryker\Zed\Customer\CustomerConfig` | getCustomerSuggestionLimit() | 20 | Maximum number of customers suggested for the **Customer** assignment type. |
| `Spryker\Zed\CompanyGui\CompanyGuiConfig` | getCompanySuggestionLimit() | 20 | Maximum number of companies suggested for the **Company** assignment type. |
| `Spryker\Zed\CompanyBusinessUnitGui\CompanyBusinessUnitGuiConfig` | getCompanyBusinessUnitSuggestionLimit() | 20 | Maximum number of business units suggested for the **Business Unit** assignment type. |
| `Spryker\Zed\CustomerGroup\CustomerGroupConfig` | getCustomerGroupSuggestionLimit() | 20 | Maximum number of customer groups suggested for the `customer-group` discount rule field. |

## Install product lists per customer group

Product lists per customer group let you control which products the buyers of a customer group see. You assign whitelists and blacklists to a customer group in the Back Office or by data import, and every buyer of the group gets them on the Storefront. For how the product lists apply, see [Product lists of a customer group](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html#product-lists-of-a-customer-group).

### Prerequisites for product lists per customer group

Install the following features:

| NAME | VERSION | INSTALLATION GUIDE |
| --- | --- | --- |
| B2B Customer Groups | {{page.release_tag}} | [Install feature core](#install-feature-core) |
| Product Lists | {{page.release_tag}} | [Install the Product Lists feature](/docs/pbc/all/product-information-management/latest/base-shop/install-and-upgrade/install-features/install-the-product-lists-feature.html) |

Without further setup, a buyer gets only the product lists of the customer groups the customer is assigned to directly. To apply the product lists of a customer group to the company users of its companies and business units, register `CompanyUserCustomerGroupProviderPlugin` as described in [Optional: Apply customer-group discounts to companies and business units](#optional-apply-customer-group-discounts-to-companies-and-business-units). The plugin provides these groups to every consumer of the customer groups of a customer, so the `customer-group` discount condition also matches them.

### 1) Update the required modules

The `ProductList` module collects the product lists of a customer from a plugin stack, so that customer groups and merchant relationships can both add lists. Product lists per customer group require `spryker-feature/customer-experience-management` 3.0.0 or later.

Version 3.0.0 is a major release: it requires the `spryker/product-list`, `spryker/product-list-extension`, and `spryker/product-list-gui-extension` modules and adds the `spy_customer_group_to_product_list` table. If your project uses version 2.x, `composer update` does not move it to 3.0.0, because your `composer.json` constrains the package to `^2`. Require the new major version together with the product list modules:

```bash
composer require "spryker-feature/customer-experience-management:^3.0.0" "spryker/product-list:^1.11.0" "spryker/product-list-extension:^1.2.0" --update-with-dependencies
```

If your project uses merchant relationships, also update `spryker/merchant-relationship-product-list` to the version that provides `MerchantRelationshipCustomerProductListCollectionExpanderPlugin`:

```bash
composer update spryker/merchant-relationship-product-list --with-dependencies
```

{% info_block warningBox "Verification" %}

Make sure the following plugin interface exists: `vendor/spryker/product-list-extension/src/Spryker/Zed/ProductListExtension/Dependency/Plugin/CustomerProductListCollectionExpanderPluginInterface.php`.

{% endinfo_block %}

### 2) Generate transfer objects for product lists

The `spy_customer_group_to_product_list` table that stores the assignments is created when you [set up the database schema](#set-up-the-database-schema-and-transfer-objects) of the feature core. If you updated the modules in the previous step, apply the schema and generate the transfer objects again:

```bash
docker/sdk console propel:install
docker/sdk console transfer:generate
```

{% info_block warningBox "Verification" %}

Make sure the `spy_customer_group_to_product_list` table exists in the database.

Make sure the following changes have been applied in transfer objects:

| TRANSFER | TYPE | EVENT | PATH |
| --- | --- | --- | --- |
| CustomerGroupToProductListAssignment | class | created | src/Generated/Shared/Transfer/CustomerGroupToProductListAssignmentTransfer |
| CustomerGroup.productListAssignment | property | created | src/Generated/Shared/Transfer/CustomerGroupTransfer |

{% endinfo_block %}

### 3) Set up behavior for product lists

#### Collect the product lists of a customer

To add the product lists of customer groups to a customer, the customer transfer must be expanded by a plugin that collects the lists of every source. Register the following plugin. If your project registers `Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\Customer\ProductListCustomerTransferExpanderPlugin`, which is deprecated, replace it with this plugin at the same position:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ProductListCollectionCustomerTransferExpanderPlugin | Starts an empty product list collection on the customer, runs the `CustomerProductListCollectionExpanderPluginInterface` stack, and removes duplicate product list IDs. | Registered after the plugins that expand the customer with its company user. | Spryker\Zed\ProductList\Communication\Plugin\Customer |

**src/Pyz/Zed/Customer/CustomerDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\Customer;

use Spryker\Zed\BusinessOnBehalf\Communication\Plugin\Customer\DefaultCompanyUserCustomerTransferExpanderPlugin;
use Spryker\Zed\CompanyUser\Communication\Plugin\Customer\CustomerTransferCompanyUserExpanderPlugin;
use Spryker\Zed\Customer\CustomerDependencyProvider as SprykerCustomerDependencyProvider;
use Spryker\Zed\ProductList\Communication\Plugin\Customer\ProductListCollectionCustomerTransferExpanderPlugin;

class CustomerDependencyProvider extends SprykerCustomerDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\Customer\Dependency\Plugin\CustomerTransferExpanderPluginInterface>
     */
    protected function getCustomerTransferExpanderPlugins(): array
    {
        return [
            new CustomerTransferCompanyUserExpanderPlugin(),
            new DefaultCompanyUserCustomerTransferExpanderPlugin(),
            new ProductListCollectionCustomerTransferExpanderPlugin(),
        ];
    }
}
```

Do not register both plugins. The deprecated plugin keeps the product lists of the merchant relationships only, and without the new plugin no customer group list is added.

{% info_block warningBox "Product lists set by project code" %}

The new plugin rebuilds the product list collection for every customer, including a customer without a business unit, and replaces the collection that is already on the customer transfer. If your project sets product list IDs on the customer transfer in another place, those IDs are dropped. To keep them, do one of the following:

- Recommended: Move that code into a plugin that implements `CustomerProductListCollectionExpanderPluginInterface` and register it in the stack below. Its IDs are then deduplicated with the IDs of the other sources.
- If the code is a customer transfer expander plugin, register it after `ProductListCollectionCustomerTransferExpanderPlugin`. The plugin must add its IDs to the existing collection instead of replacing it. Duplicate IDs are not removed.

{% endinfo_block %}

Register the plugins that add the product lists of customer groups and merchant relationships, and the plugin that prevents deleting a product list that is assigned to a customer group. `MerchantRelationshipCustomerProductListCollectionExpanderPlugin` is needed only if your project uses merchant relationships and has the `MerchantRelationshipProductList` module installed. Otherwise, leave it out, as the plugin class does not exist without the module.

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| MerchantRelationshipCustomerProductListCollectionExpanderPlugin | Optional. Adds the product lists of the merchant relationships of the business unit of the customer's company user. | The `MerchantRelationshipProductList` module is installed. | Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\ProductList |
| CustomerGroupCustomerProductListCollectionExpanderPlugin | Adds the product lists of the customer groups of the customer: the groups the customer is assigned to directly and the groups provided by `CustomerGroupProviderPluginInterface` plugins. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\ProductList |
| CustomerGroupProductListDeletePreCheckPlugin | Refuses to delete a product list that is assigned to a customer group. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\ProductList |

**src/Pyz/Zed/ProductList/ProductListDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductList;

use Spryker\Zed\MerchantRelationshipProductList\Communication\Plugin\ProductList\MerchantRelationshipCustomerProductListCollectionExpanderPlugin;
use Spryker\Zed\ProductList\ProductListDependencyProvider as SprykerProductListDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\ProductList\CustomerGroupCustomerProductListCollectionExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\ProductList\CustomerGroupProductListDeletePreCheckPlugin;

class ProductListDependencyProvider extends SprykerProductListDependencyProvider
{
    /**
     * @return list<\Spryker\Zed\ProductListExtension\Dependency\Plugin\CustomerProductListCollectionExpanderPluginInterface>
     */
    protected function getCustomerProductListCollectionExpanderPlugins(): array
    {
        return [
            new MerchantRelationshipCustomerProductListCollectionExpanderPlugin(), // Only if your project uses merchant relationships.
            new CustomerGroupCustomerProductListCollectionExpanderPlugin(),
        ];
    }

    /**
     * @return array<\Spryker\Zed\ProductListExtension\Dependency\Plugin\ProductListDeletePreCheckPluginInterface>
     */
    protected function getProductListDeletePreCheckPlugins(): array
    {
        return [
            new CustomerGroupProductListDeletePreCheckPlugin(),
        ];
    }
}
```

The order of the collection expander plugins does not matter: each plugin only adds product list IDs, and duplicates are removed.

#### Manage the product lists in the Back Office

Register the following plugins to add the **Manage Relations** tab, save its selections, and show the product lists on the page that displays a customer group and on the edit page of a product list:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| ManageRelationsCustomerGroupFormTabExpanderPlugin | Adds the **Manage Relations** tab with the **Product Lists** section to the pages that create and edit a customer group. | `ProductListCustomerGroupFormExpanderPlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| ProductListCustomerGroupFormExpanderPlugin | Adds the fields that carry the product lists selected to be assigned and de-assigned, and validates them on save. | `ProductListCustomerGroupPostSavePlugin` is registered. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| ProductListCustomerGroupPostSavePlugin | Saves the product list assignments of a customer group in the transaction of the customer group save. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| ProductListCustomerGroupViewExpanderPlugin | Adds the **Product Lists** panel to the page that shows a customer group. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup |
| CustomerGroupProductListUsedByTableExpanderPlugin | Adds the customer groups of a product list to the **Used By** tab of the product list edit page. | None | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\ProductListGui |

**src/Pyz/Zed/CustomerGroup/CustomerGroupDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\CustomerGroup;

use Spryker\Zed\CustomerGroup\CustomerGroupDependencyProvider as SprykerCustomerGroupDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\ManageRelationsCustomerGroupFormTabExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\ProductListCustomerGroupFormExpanderPlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\ProductListCustomerGroupPostSavePlugin;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\CustomerGroup\ProductListCustomerGroupViewExpanderPlugin;

class CustomerGroupDependencyProvider extends SprykerCustomerGroupDependencyProvider
{
    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupPostSavePluginInterface>
     */
    protected function getCustomerGroupPostSavePlugins(): array
    {
        return [
            new ProductListCustomerGroupPostSavePlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupFormTabExpanderPluginInterface>
     */
    protected function getCustomerGroupFormTabExpanderPlugins(): array
    {
        return [
            new ManageRelationsCustomerGroupFormTabExpanderPlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupFormExpanderPluginInterface>
     */
    protected function getCustomerGroupFormExpanderPlugins(): array
    {
        return [
            new ProductListCustomerGroupFormExpanderPlugin(),
        ];
    }

    /**
     * @return list<\Spryker\Zed\CustomerGroupExtension\Dependency\Plugin\CustomerGroupViewExpanderPluginInterface>
     */
    protected function getCustomerGroupViewExpanderPlugins(): array
    {
        return [
            new ProductListCustomerGroupViewExpanderPlugin(),
        ];
    }
}
```

**src/Pyz/Zed/ProductListGui/ProductListGuiDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\ProductListGui;

use Spryker\Zed\ProductListGui\ProductListGuiDependencyProvider as SprykerProductListGuiDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\ProductListGui\CustomerGroupProductListUsedByTableExpanderPlugin;

class ProductListGuiDependencyProvider extends SprykerProductListGuiDependencyProvider
{
    /**
     * @return array<\Spryker\Zed\ProductListGuiExtension\Dependency\Plugin\ProductListUsedByTableExpanderPluginInterface>
     */
    protected function getProductListUsedByTableExpanderPlugins(): array
    {
        return [
            new CustomerGroupProductListUsedByTableExpanderPlugin(),
        ];
    }
}
```

Add these plugins to the plugins that you registered in [Set up behavior](#set-up-behavior) of the feature core. As for the **Companies** tab, register the tab, form, and post-save plugins together. To change the position of the **Manage Relations** tab, add `ManageRelationsCustomerGroupFormTabExpanderPlugin::TAB_NAME` to the tab order, as described in [Optional: Change the order of the tabs](#optional-change-the-order-of-the-tabs). By default, the tab is displayed last.

#### Grant access to the product list tables

A Back Office role with restricted access rules shows empty **Product Lists** tables until you allow the following:

| BUNDLE | CONTROLLER | ACTIONS |
| --- | --- | --- |
| customer-experience-management | available-product-list-table | selectable-table |
| customer-experience-management | assigned-product-list-table | selectable-table, table |

The **Edit** buttons of the **Product Lists** panel open the edit page of the product list, so the role also needs access to `product-list-gui/edit`. If your project uses Persistence ACL for Back Office users, also allow the `SpyCustomerGroupToProductList` entity.

Clear the caches so that the new plugins, routes, and translations take effect:

```bash
docker/sdk console cache:empty-all
docker/sdk console router:cache:warm-up:backoffice
docker/sdk console translator:generate-cache
docker/sdk console twig:cache:warmer
```

{% info_block warningBox "Verification" %}

1. In the Back Office, go to **Customers&nbsp;<span aria-label="and then">></span> Customer Groups** and click **Edit** next to a customer group.
2. Click the **Manage Relations** tab. Make sure the **Product Lists** section lists product lists in the **Available product lists** table.
3. Select a product list and click **Save**. Open the edit page of the group again, and make sure the product list is listed in the **Assigned product lists** table.
4. On the page that shows the group, make sure the **Product Lists** panel lists the product list.
5. Go to **Catalog&nbsp;<span aria-label="and then">></span> Product Lists** and open the product list. Make sure the **Used By** tab lists the customer group, and its **Edit** button opens the **Manage Relations** tab of the group.
6. Try to delete the product list. Make sure the deletion is refused with a message that names the customer group.
7. On the Storefront, log in as a customer of the group. If the product list is a whitelist, make sure only its products are displayed in the catalog. If it is a blacklist, make sure its products are not displayed.

{% endinfo_block %}

### 4) Import product list assignments

Use the `customer-group-product-list` data importer to assign product lists to customer groups in bulk. The file only adds assignments. For its columns and the rows that are rejected, see [File details: customer_group_to_product_list.csv](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-and-export-data/file-details-customer-group-to-product-list.csv.html).

1. Prepare your data according to your requirements. For example, `data/import/common/common/customer_group_to_product_list.csv`:

```csv
customer_group_name,product_list_key
Trial Accounts,pl-008
```

2. Register the following plugin to enable data import:

| PLUGIN | SPECIFICATION | PREREQUISITES | NAMESPACE |
| --- | --- | --- | --- |
| CustomerGroupProductListDataImportPlugin | Imports the product list assignments of customer groups. | The customer groups and the product list keys exist. | SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport |

**src/Pyz/Zed/DataImport/DataImportDependencyProvider.php**

```php
<?php

namespace Pyz\Zed\DataImport;

use Spryker\Zed\DataImport\DataImportDependencyProvider as SprykerDataImportDependencyProvider;
use SprykerFeature\Zed\CustomerExperienceManagement\Communication\Plugin\DataImport\CustomerGroupProductListDataImportPlugin;

class DataImportDependencyProvider extends SprykerDataImportDependencyProvider
{
    protected function getDataImporterPlugins(): array
    {
        return [
            new CustomerGroupProductListDataImportPlugin(),
        ];
    }
}
```

3. Add the data entity to the data import configuration, after `product-list` and `customer-group`:

**data/import/local/full_EU.yml**

```yaml
    - data_entity: customer-group-product-list
      source: data/import/common/common/customer_group_to_product_list.csv
```

Repeat the change for every data import configuration file your project uses.

4. Import data:

```bash
docker/sdk console data:import --config=data/import/local/full_EU.yml customer-group-product-list
```

{% info_block warningBox "Verification" %}

1. Make sure the command reports `Import status: Successful`.
2. In the Back Office, open one of the imported customer groups. Make sure the **Product Lists** panel lists the imported product lists.

{% endinfo_block %}
