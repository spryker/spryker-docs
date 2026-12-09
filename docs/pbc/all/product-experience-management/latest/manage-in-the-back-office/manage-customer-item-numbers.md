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

Customer item numbers also reach the shop in two other ways: a shop operator loads them in bulk with the `customer-item-number` data importer, and company users create, correct, and remove their own numbers on the product details page, one product at a time. The Back Office works across all owners in one list, which is what you need to look up the number a company currently uses for a product, to fix a number that was imported wrongly, or to maintain the numbers of a buyer who does not do it themselves. A change you make here applies to the whole list of the owner, so every company user who shares that list sees it.

To start working with customer item numbers, go to **Catalog&nbsp;<span aria-label="and then">></span> Customer Item Numbers**.

## Prerequisites

Each section contains reference information. Review it before you start, or look up the necessary information as you go through the process.

- Your Back Office user needs access to the `product-experience-management` bundle. If you cannot open the page, ask an administrator to add the rule to your role. For details, see [Create user roles](/docs/pbc/all/user-management/latest/base-shop/manage-in-the-back-office/manage-user-roles/create-user-roles.html).
- Learn [who shares a list of customer item numbers](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html#who-shares-a-list-of-customer-item-numbers). The *owner level* of your shop — company, company business unit, or customer — decides which owner columns the list shows and which owner fields you fill in. The level is set once during installation and is the same for all lists.

{% info_block infoBox "Owner level in this document" %}

The screenshots in this document are taken in a shop that uses the default owner level, `company`. The pages are the same at the other levels, except for the owner columns and fields described in each reference table.

{% endinfo_block %}

## View the list of customer item numbers

The **Customer Item Numbers** page lists the customer item numbers of the configured owner level, including the inactive ones. By default, the list is sorted by **Updated**, newest first.

![List of customer item numbers in the Back Office, showing the company, item number, product, status, source, and actions of each entry](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/manage-in-the-back-office/manage-customer-item-numbers/customer-item-numbers-list.png)

### Reference information: list of customer item numbers

<div class="width-100">

| COLUMN | DESCRIPTION |
| --- | --- |
| Company | Company the number belongs to. Shown at all owner levels. |
| Business unit | Business unit the number belongs to. Shown at the `company_business_unit` owner level only. |
| Customer | Name and email address of the customer the number belongs to. Shown at the `customer` owner level only. |
| Customer item number | The number the buyer uses for the product in their own system. |
| Product SKU | SKU and name of the concrete product the number points to. |
| Status | `Active`: the number is used in the Storefront, in search, and in quick order. `Inactive`: the number is kept but not used in the Storefront. |
| Source | Where the last change came from: `Import`, `Back Office`, or `Storefront`. |
| Updated by | User who made the last change. Empty for imported numbers. |
| Updated | Date and time of the last change. |
| Actions | **Activate** and **Deactivate** change the status without opening the item number. |

</div>

## Filter and search the list

To narrow the list, use the filters above the table and click **Apply filters**. In all filters except **STATUS**, you can select several values.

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
2. Select the owner of the number. At the `company` owner level, select a **COMPANY**. At the other levels, also select a **BUSINESS UNIT** or a **CUSTOMER**. The business unit and customer lists offer only the entries of the company you selected.
3. Enter a **CUSTOMER ITEM NUMBER**.
4. In **PRODUCT**, enter at least two characters of a product name or SKU, then select a concrete product from the suggestions.
5. Select a **STATUS**. New numbers are `Active` by default.
6. Save your changes:
    - To save the number and return to the list, click **Save**.
    - To save the number and enter another one, click **Save and add another**. The **Add item number** page opens again with empty fields.

![Add item number page with the company, customer item number, product, and status fields](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/manage-in-the-back-office/manage-customer-item-numbers/add-item-number.png)

An owner has at most one number per product. If the owner you selected already has an entry for the product, active or inactive, saving does not create a second one: the item number and the status you entered replace the stored ones, and the success message names the number that was replaced. For example: `The product already had the item number ACME-1001. The record was updated.`

The page tells you this before you save. As soon as you have selected the owner and the product, in either order, a warning below the fields names the number the owner already has: `Acme Corporation already uses ACME-1001 for this product.` When you then enter a different number, the line also names what saving would change it to: `Acme Corporation already uses ACME-1001 for this product. Saving changes it to ACME-2002.`

At the `company_business_unit` and `customer` owner levels, the line names the company too, because business unit and customer names repeat between companies: `Acme Corporation / Berlin Office already uses …`. It appears once you have selected the business unit or the customer, not with the company alone.

**Tips and tricks**

- Saving sets **Source** to `Back Office` and **Updated by** to your name, whatever the previous source was.
- A number you add in the Back Office reaches the Storefront and the search after publish and synchronization have run, which usually takes a few minutes.

### Reference information: add a customer item number

<div class="width-100">

| ATTRIBUTE | DESCRIPTION |
| --- | --- |
| COMPANY | Company the number belongs to. Required at all owner levels. |
| BUSINESS UNIT | Business unit the number belongs to. Required at the `company_business_unit` owner level, and not shown at the other levels. |
| CUSTOMER | Customer the number belongs to. Required at the `customer` owner level, and not shown at the other levels. A customer who belongs to several business units of the company is offered once. |
| CUSTOMER ITEM NUMBER | The number the buyer uses for the product. Up to 255 characters. Allowed characters are letters, digits, space, and `- _ . / # + : ( )`. Leading and trailing spaces are removed. One owner cannot use the same number for two products, and the check ignores letter case. |
| PRODUCT | Concrete product the number points to. Enter at least two characters of a product name or SKU to get suggestions. |
| STATUS | `Active`: the number is used in the Storefront immediately. `Inactive`: the number is stored but not used. The default value is `Active`. |

</div>

## Edit a customer item number

1. On the **Customer Item Numbers** page, in the row of the number you want to change, click **Edit**.
   The **Edit item number** page opens.
2. Change the **CUSTOMER ITEM NUMBER**, the **STATUS**, or both.
3. Click **Save**.

![Edit item number page showing the read-only company and product above the editable item number and status fields](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/manage-in-the-back-office/manage-customer-item-numbers/edit-item-number.png)

The owner and the product are shown as text and cannot be changed, because together they identify the entry. To move a number to another owner or product, deactivate the entry and add a new one.

The validation rules are the same as on the **Add item number** page. See [Reference information: add a customer item number](#reference-information-add-a-customer-item-number).

## Activate or deactivate a customer item number

Deactivating a number removes it from the Storefront, the catalog search, and quick order, but keeps the entry so that you can activate it again later. A number that a buyer deleted in the Storefront ends up in the same state: the entry stays in the list with the status `Inactive`.

To change the status of a number, click **Activate** or **Deactivate** in its row. Both actions apply immediately, without a confirmation step. The **Source** and **Updated by** values of the entry are set to `Back Office` and your name.

An inactive number does not block the same number on another product of the same owner. Numbers already stored on placed orders are not affected: an order keeps the number that was valid when it was placed.

## Next steps

- [Configure the maximum number of item numbers per owner](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html#configure-the-limit-per-owner-in-the-back-office)
- [Import customer item numbers](/docs/pbc/all/product-experience-management/latest/customer-item-numbers-feature-overview.html#import-customer-item-numbers)