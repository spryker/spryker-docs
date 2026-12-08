---
title: Manage customer groups
description: Learn how to create, edit and manage customer groups in the Spryker Back Office.
last_updated: Dec 8, 2026
template: back-office-user-guide-template
originalLink: https://documentation.spryker.com/2021080/docs/managing-customer-groups
originalArticleId: 3540b410-11bf-4d1f-a9f6-306009db8740
redirect_from:
  - /2021080/docs/managing-customer-groups
  - /2021080/docs/en/managing-customer-groups
  - /docs/managing-customer-groups
  - /docs/en/managing-customer-groups
  - /docs/scos/user/back-office-user-guides/202200.0/customer/customer-customer-access-customer-groups/managing-customer-groups.html
  - /docs/scos/user/back-office-user-guides/202204.0/customer/customer-customer-access-customer-groups/managing-customer-groups.html
  - /docs/scos/user/back-office-user-guides/202311.0/customer/customer-customer-access-customer-groups/managing-customer-groups.html
  - /docs/scos/user/back-office-user-guides/202204.0/customer/manage-customer-groups.html
related:
  - title: Customer Groups overview
    link: docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html
---

This article describes how to create customer groups in the Back Office. By default, customer groups are only used when [defining discount conditions](/docs/pbc/all/discount-management/latest/base-shop/manage-in-the-back-office/create-discounts.html#define-on-what-conditions-the-discount-can-be-applied). A developer can configure customer groups to be used in other parts of the Back Office.

With the [B2B Customer Groups feature](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-b2b-customer-groups-feature.html), a customer group can also hold companies and business units. By default, discount conditions evaluate only the customers of a group. To have the `customer-group` discount condition also evaluate the company users of the assigned companies and business units, enable it as described in [Apply customer-group discounts to companies and business units](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-b2b-customer-groups-feature.html#optional-apply-customer-group-discounts-to-companies-and-business-units). For how these memberships behave, see [Customer Groups overview](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html#company-and-business-unit-memberships).

The B2B Customer Groups feature also lets you assign product lists to a customer group, to control which products the buyers of the group see. For how these product lists apply, see [Product lists of a customer group](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html#product-lists-of-a-customer-group).

## Prerequisites

To start working with customer groups, go to **Customers&nbsp;<span aria-label="and then">></span> Customer Groups**.

Review the [reference information](#reference-information-manage-customer-groups) before you start or look up the necessary information as you go through the process.

## Filter customer groups by assignment

To find the customer groups that a specific customer, company, or business unit is assigned to, filter the list:

1. On the **Customer groups** page, for **Assignment type**, select **Customer**, **Company**, or **Business Unit**.
2. In **Assigned to**, enter at least three characters and select the customer, company, or business unit from the suggestions.
    - Customers are suggested by email address, first name, last name, or customer reference.
    - Companies are suggested by name.
    - Business units are suggested by name across all companies. Each suggestion shows the company of the business unit.
3. Click **Apply filters**.
    The list shows only the customer groups the selected customer, company, or business unit is assigned to directly. For example, filtering by a company does not list the groups of its business units.

To show all customer groups again, click **Reset filters**. Changing **Assignment type** clears **Assigned to**.

The filter is displayed only if the B2B Customer Groups feature is installed with the filter enabled.

## Create a customer group

1. On the **Customer groups** page, click **Add Customer Group**.
2. On the **Add a customer group**, page, enter a **NAME**.
3. Optional: Enter a **DESCRIPTION**.
4. Click the **Customers** tab.
5. On the **Available customers** subtab, select the checkboxes next to the customers you want to add to the group.
6. Optional: To add companies to the group, click the **Companies** tab. On the **Available companies** subtab, select the checkboxes next to the companies you want to add.
    The selected companies are listed on the **Companies to be assigned** subtab.
7. Optional: To add business units to the group, click the **Business Units** tab. On the **Available business units** subtab, select the checkboxes next to the business units you want to add.
    The selected business units are listed on the **Business units to be assigned** subtab.
8. Optional: To assign product lists to the group, click the **Manage Relations** tab. In the **Product Lists** section, on the **Available product lists** subtab, select the checkboxes next to the product lists you want to assign.
    The selected product lists are listed on the **Product lists to be assigned** subtab.
9. Click **Save**.
    This opens the **Customer Groups** page with a success message displayed. The group is displayed in the list.

The **Companies**, **Business Units**, and **Manage Relations** tabs are displayed only if the B2B Customer Groups feature is installed.

## Edit a customer group

1. On the **Customer groups** page, click **Edit** next to the group you want to edit.
2. On the **Edit customer group** page, enter the **NAME**.
3. Update the **DESCRIPTION**.
4. Click the **Customers** tab.
5. On the **Available customers** subtab, select the checkboxes next to the customers you want to add to the group.
    The selected customers are listed on the **Selected customers to assign** subtab.
6. On the **Assigned customers** subtab, select the checkboxes next to the customers you want to remove from the group. To select all the customers on the page, click **Select all**.
    The selected customers are listed on the **Selected customers to de-assign** subtab.
7. Optional: Click the **Companies** tab and do any of the following:
    - To add companies, on the **Available companies** subtab, select the checkboxes next to the companies you want to add. The selected companies are listed on the **Companies to be assigned** subtab.
    - To remove companies, on the **Assigned companies** subtab, select the checkboxes next to the companies you want to remove. The selected companies are listed on the **Companies to be de-assigned** subtab.
8. Optional: Click the **Business Units** tab and do any of the following:
    - To add business units, on the **Available business units** subtab, select the checkboxes next to the business units you want to add. The selected business units are listed on the **Business units to be assigned** subtab.
    - To remove business units, on the **Assigned business units** subtab, select the checkboxes next to the business units you want to remove. The selected business units are listed on the **Business units to be de-assigned** subtab.
9. Optional: Click the **Manage Relations** tab and, in the **Product Lists** section, do any of the following:
    - To assign product lists, on the **Available product lists** subtab, select the checkboxes next to the product lists you want to assign. The selected product lists are listed on the **Product lists to be assigned** subtab.
    - To remove product lists, on the **Assigned product lists** subtab, select the checkboxes next to the product lists you want to remove. The selected product lists are listed on the **Product lists to be de-assigned** subtab.
10. Click **Save**.
    This opens the **View customer group** page with a success message displayed.

Adding or removing a company does not add or remove its business units, and the other way around. To change both, select them on both tabs.

Buyers who are already logged in get the changed product lists at their next login, company user switch, or checkout.

If the save fails validation, for example, because another customer group already has the name, the page shows the error. The **Companies**, **Business Units**, and **Manage Relations** tabs keep your selections.

## View a customer group

On the **Customer groups** page, click **View** next to the group you want to view.

The **View customer group** page shows the **General Information** panel with the name and description of the group, and the **Customers** panel with its customers. With the B2B Customer Groups feature, the page also shows the **Companies**, **Business Units**, and **Product Lists** panels. To open the edit page of a company, business unit, or product list, click **Edit** next to it. The panels are expanded when the page opens. To collapse or expand a panel, click its title.

## Reference information: Manage customer groups

| ATTRIBUTE| DESCRIPTION |
|---|---|
| NAME | Unique identifier of the group. You will use it to identify the group when adding a discount condition. |
| DESCRIPTION | Description. |

The tables on the **Companies**, **Business Units**, and **Manage Relations** tabs and panels have the following columns:

| TABLE | COLUMNS | SEARCH BY |
|---|---|---|
| Companies | **ID**, **Company**, **Customers** | Company name. |
| Business units | **ID**, **Business unit**, **Company**, **Customers** | Business unit name and company name. |
| Product lists | **ID**, **Title**, **Type** | Product list title. |

You can sort the tables by every column except **Customers**. The **Type** column shows whether a product list is a whitelist or a blacklist. The **Customers** column counts the company users of a company, or the company users directly in a business unit, including inactive ones. It does not count the users of child business units.

You select companies, business units, and product lists one at a time. A single save accepts up to 1,000 companies to be assigned and up to 1,000 companies to be de-assigned. The same limits apply to business units and product lists.

The **Product Lists** section of the **Manage Relations** tab rejects the save with one of the following errors when the selection is not valid, for example, because another user changed the assignments of the group after you opened the page:

| ERROR | CAUSE |
|---|---|
| `Unknown product list IDs: {IDs}.` | A selected product list no longer exists, for example, because it was deleted after you opened the page. |
| `Product list IDs selected to be both assigned and de-assigned: {IDs}.` | The same product list is selected to be assigned and to be de-assigned. |
| `Product list IDs already assigned to the customer group: {IDs}.` | A product list selected to be assigned is already assigned to the group. |
| `Product list IDs not assigned to the customer group: {IDs}.` | A product list selected to be de-assigned is not assigned to the group. |
| `At most {limit} entries can be selected at a time.` | More than 1,000 product lists are selected to be assigned or to be de-assigned. |

To fix the error, reload the edit page and select the product lists again.
