---
title: Manage customer item numbers in the Back Office
description: Learn how to view, filter, create, edit, activate, and deactivate customer item numbers in the Spryker Back Office.
last_updated: Dec 9, 2026
template: back-office-user-guide-template
related:
  - title: Customer Item Numbers feature overview
    link: docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html
  - title: Install the Customer Item Numbers feature
    link: docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html
---

This document describes how to manage [customer item numbers](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html) in the Back Office.

Customer item numbers also reach the shop in two other ways: a shop operator [loads them in bulk](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html#import-customer-item-numbers) with the `customer-item-number` data importer, and company users create, correct, and remove their own numbers on the product details page, one product at a time. The Back Office provides a single list of customer item numbers across all owners. Use it to look up the number a company currently uses for a product, correct an incorrectly imported number, or maintain numbers for buyers who do not manage them themselves. A change you make here applies to the whole list of the owner, so every company user who shares that list sees it.

To start working with customer item numbers, go to **Catalog&nbsp;> Customer Item Numbers**.

## Prerequisites

Review the following prerequisites before you start. You can also refer to them as you work through the procedures.

- Your Back Office user needs access to the `product-experience-management` bundle for the pages, and to `company-gui` and `company-business-unit-gui` for the owner suggestions. Without the latter two, the suggestion lists stay empty and the create page cannot be completed. Ask an administrator to add the rules to your role: see [Set up the Back Office management pages](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html#set-up-the-back-office-management-pages) and [Create user roles](/docs/pbc/all/user-management/latest/base-shop/manage-in-the-back-office/manage-user-roles/create-user-roles.html).
- Review [who shares a list of customer item numbers](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html#who-shares-a-list-of-customer-item-numbers) to understand how ownership works. Your shop's *owner level*—company, company business unit, or customer—determines which owner columns appear in the list and which owner fields you must complete. The level is set once during installation and is the same for all lists.
- Each owner can hold a limited number of customer item numbers. Once the owner reaches it, saving another number fails with `You can save max. <limit> item numbers.`. For details, see [Configure the limit per owner in the Back Office](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html#configure-the-limit-per-owner-in-the-back-office).

{% info_block infoBox "Owner level in this document" %}

The screenshots in this document are taken in a shop that uses the default owner level, `company`. The pages are the same at the other levels, except for the owner columns and fields described in each reference table.

{% endinfo_block %}

## View the list of customer item numbers

The **Customer Item Numbers** page displays all customer item numbers for the configured owner level, including inactive entries. By default, the list is sorted by **Updated**, with the newest entries first.

![List of customer item numbers in the Back Office, showing the company, item number, product, status, source, and actions of each entry](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/manage-in-the-back-office/manage-customer-item-numbers/customer-item-numbers-list.png)

### Reference information: list of customer item numbers

<div class="width-100">

| COLUMN | DESCRIPTION |
| --- | --- |
| Company | Company the number belongs to. Shown at all owner levels. |
| Business unit | Business unit the number belongs to. Shown at the `company_business_unit` owner level only. |
| Customer | Name and email address of the customer the number belongs to. Shown at the `customer` owner level only. |
| Customer item number | The number the buyer uses for the product in their own system. |
| Product SKU | SKU of the concrete product the number points to, as a link to the product, followed by the product name in brackets. Products without a name show the SKU alone. |
| Status | `Active`: the number is used in the Storefront, in search, and in quick order. `Inactive`: the number is kept but not used in the Storefront. |
| Source | Where the last change came from: `Import`, `Back Office`, or `Storefront`. |
| Updated by | User who made the last change. Shows `—` for numbers whose last change came from an import. |
| Updated | Date and time of the last change. |
| Actions | **Edit** opens the entry for changing. **Activate** and **Deactivate** change the status without opening the entry. A row shows **Deactivate** when the number is active, and **Activate** when it is inactive. |

</div>

## Filter and search the list

To narrow the list, use the filters above the table and click **Apply filters**. You can select multiple values in every filter except **STATUS**.

To find a number by text, enter it in **SEARCH**. The search matches the customer item number, the product SKU, and the product name. At the `customer` owner level, it also matches the first name, last name, and email address of the customer. You can combine the search with the filters.

### Reference information: filter and search the list

<div class="width-100">

| FILTER | DESCRIPTION |
| --- | --- |
| COMPANY | Limits the list to the selected companies. |
| BUSINESS UNIT | Limits the list to the selected business units. Shown at the `company_business_unit` owner level only. |
| STATUS | Limits the list to active or to inactive numbers. |
| SOURCE | Limits the list to the selected sources: `Import`, `Back Office`, or `Storefront`. |

</div>

## Add a customer item number

1. On the **Customer Item Numbers** page, click **Add item number**.
   The **Add item number** page opens.
2. Select the owner of the number:
   - At the `company` owner level, select a **COMPANY**.
   - At the `company_business_unit` owner level, select a **COMPANY** and a **BUSINESS UNIT**.
   - At the `customer` owner level, select a **COMPANY** and a **CUSTOMER**.

   The **BUSINESS UNIT** and **CUSTOMER** fields display only entries associated with the selected company.
3. Enter a **CUSTOMER ITEM NUMBER**.
4. In **PRODUCT**, enter at least two characters of a product name or SKU, then select a concrete product from the suggestions.
5. Select a **STATUS**. New numbers are `Active` by default.
6. Save your changes:
    - To save the number and return to the list, click **Save**.
    - To save the number and enter another one, click **Save and add another**. The **Add item number** page opens again with empty fields.

![Add item number page with the company, customer item number, product, and status fields](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/manage-in-the-back-office/manage-customer-item-numbers/add-item-number.png)

Each owner can have only one customer item number per product. If an entry already exists for the selected owner and product, saving updates the existing entry instead of creating a new one. This applies to both active and inactive entries. The item number and status you enter replace the existing values, and the success message identifies the previous item number. For example: `The product already had the item number ACME-1001. The record was updated.`

The page also warns you about an existing entry before you save. After you select both the owner and the product, a message below the fields displays the existing customer item number. You can select the owner and product in either order: `Acme Corporation already uses ACME-1001 for this product.` When you then enter a different number, the line also names what saving would change it to: `Acme Corporation already uses ACME-1001 for this product. Saving changes it to ACME-2002.`

At the `company_business_unit` and `customer` owner levels, the line names the company too, because business unit and customer names repeat between companies: `Acme Corporation / Berlin Office already uses …`. It appears once you have selected the business unit or the customer, not with the company alone.

**Tips**

- Saving sets **Source** to `Back Office` and **Updated by** to your name, whatever the previous source was.
- A customer item number you add in the Back Office becomes available in the Storefront and search after the publish and synchronization processes finish. This usually takes a few minutes.

### Reference information: add a customer item number

<div class="width-100">

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| COMPANY | Company the number belongs to. Required at all owner levels. |
| BUSINESS UNIT | Business unit the number belongs to. Required at the `company_business_unit` owner level, and not shown at the other levels. |
| CUSTOMER | Customer the number belongs to. Required at the `customer` owner level, and not shown at the other levels. A customer who belongs to several business units of the company is offered once. |
| CUSTOMER ITEM NUMBER | The number the buyer uses for the product. The value can contain up to 255 characters, including letters, digits, spaces, and the following special characters: `- _ . / # + : ( )`. Leading and trailing spaces are removed. An owner can use a number for only one active product. The check is case-insensitive. |
| PRODUCT | Concrete product the number points to. Enter at least two characters of a product name or SKU to get suggestions. |
| STATUS | `Active`: the number is used in the Storefront, in search, and in quick order. `Inactive`: the number is stored but not used. The default value is `Active`. |

</div>

## Edit a customer item number

1. On the **Customer Item Numbers** page, in the row of the number you want to change, click **Edit**.
   The **Edit item number** page opens.
2. Update the **CUSTOMER ITEM NUMBER**, the **STATUS**, or both.
3. Click **Save**.

![Edit item number page showing the read-only company and product above the editable item number and status fields](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/manage-in-the-back-office/manage-customer-item-numbers/edit-item-number.png)

The owner and the product are shown as text and cannot be changed, because together they identify the entry. To move a number to another owner or product, deactivate the entry and add a new one.

The validation rules are the same as on the **Add item number** page. See [Reference information: add a customer item number](#reference-information-add-a-customer-item-number).

## Activate or deactivate a customer item number

When you deactivate a customer item number, it is no longer available in the Storefront, catalog search, or quick order. However, the entry remains in the list, allowing you to activate it again later. When a buyer deletes a customer item number in the Storefront, the entry also remains in the list with the status `Inactive`, with **Source** `Storefront` and the buyer's name in **Updated by**.

To change the status of a number, click **Activate** or **Deactivate** in its row. Neither action asks for confirmation. The **Source** and **Updated by** values of the entry are set to `Back Office` and your name. The list shows the new status at once, but the Storefront, search, and quick order follow it only after the publish and synchronization processes finish, which usually takes a few minutes.

You cannot activate a number while the same owner uses it actively on another product. The entry stays inactive, and the page shows `This item number is already used for another product.`. Deactivate the other entry first.

An inactive number does not block the same number on another product of the same owner. Numbers already stored on placed orders are not affected: an order keeps the number that was valid when it was placed.
