---
title: Customer Item Numbers feature overview
description: Let B2B buyers find, order, and track products with their own item numbers next to the seller SKU.
last_updated: Dec 9, 2026
template: concept-topic-template
---

B2B buyers often order with the product numbers from their own ERP system instead of the seller's SKUs. These numbers are known as *customer item numbers*, customer part numbers, or customer material numbers. If the shop doesn't know these numbers, buyers have to look up the matching SKU for every product before they can search or order.

The *Customer Item Numbers* feature solves this by storing each buyer's numbers in the shop and linking them to your products. For example, the buyer's number `ACME-1001` points to your SKU `011_30775359`. Buyers can then:
 
- Find products by their own numbers in the search and in quick order.
- See their own number next to the SKU on product, cart, checkout, and order pages.
- Find their numbers again on invoices, order emails, and in their order history.

The feature is part of the `ProductExperienceManagement` module.

## Who shares a list of customer item numbers
 
Customer item numbers are available to *company users*. A company user is the account that connects a customer to a company and a business unit. If a customer has several company users, for example in different business units, the numbers they see depend on the company user they're acting as.
 
Customer item numbers are organized in lists. All company users who share a list see and use the same numbers. The company, business unit, or customer that a list belongs to is called the *owner* of the list. Your shop uses one of the following levels for all lists:

| OWNER LEVEL | WHO SHARES ONE LIST | EXAMPLE |
| --- | --- | --- |
| Company (default) | All company users of a company | ACME Corporation uses one list in all its business units. |
| Company business unit | All company users of a business unit | The ACME Berlin and ACME Munich business units each have their own list. |
| Customer | One customer inside one company | Every buyer of ACME has a personal list. |

Only company users have customer item numbers. Guests and customers without a company user see the shop without customer item numbers.

The level is set once, when the feature is installed. Choose it before you import the first numbers. Changing the level after go-live is not supported: you would have to delete all existing numbers, then import and publish them again in the format of the new level.

## Find products by customer item number

Company users can enter their own item number anywhere they can enter a SKU or a product name:

| PLACE | BEHAVIOR |
| --- | --- |
| Catalog search | The product that has the exact number is the first result. Products whose numbers start with the text follow, then the usual full-text results. Filters, facets, sorting, and pagination work as usual. |
| Search suggestions | Matching item numbers are shown first in **Search suggestions**. In **Products**, a matched product shows **Your item no.** with the matched part highlighted, and the SKU. |
| Quick order | The row autocomplete finds products by item number. A text paste or a CSV upload accepts item numbers in the SKU column and replaces them with the mapped SKU. Each row shows the item number and the SKU. |
| Cart quick add | The **Quick add to cart** autocomplete finds products by item number. |
| Image-to-cart search | Item numbers that are recognized in an uploaded image find products the same way as the search suggestions. |

The search rules are as follows:

- The search ignores letter case and separators. `ACME 1002`, `acme-1002`, and `ACME.1002` all find `ACME-1002`.
- A text of one character finds only an exact item number. A prefix match needs at least two characters.
- The search moves up to 20 prefix matches to the top of the results. If more numbers match, the buyer types more characters.
- Products found by SKU or by name also show the buyer's own item number, when one exists.

## Show customer item numbers in the Storefront

When a company user has a number for a product, the Storefront shows it as secondary text under the SKU: **Your item no.: ACME-1001**. Items without a number show nothing.

The number is shown on the following pages:

- Product details page, for a concrete product or a selected variant. An abstract product with several variants shows the number after the buyer selects a variant.
- Cart page and cart preview.
- Checkout shipment and summary steps.
- Shopping lists and the shopping list print view. The print view has a **Your item no.** column when at least one item has a number.
- Quote request details.

These pages always show the current number of the viewer. In a shared cart or a shared shopping list, each company user sees the numbers of their own owner.

## Manage customer item numbers in the Storefront

Company users with the **Manage customer item numbers** permission maintain the numbers of their owner on the product details page:

- **Set your item no.**: adds a number to a product that has none. An info icon next to the link explains the purpose of the number.
- **Edit**: changes the number of the product.
- **Delete**: removes the number of the product after a confirmation.

After a save or a delete, a message informs the user that the change is applied within a few minutes. Company users without the permission see the number as read-only text.

The permission applies to the whole list of the owner. For example, at the company level, an administrator who changes a number changes it for every company user of the company. By default, the permission is assigned to the Admin role of new companies.

## Manage customer item numbers in the Back Office

Shop operators maintain the numbers of any owner in the Back Office, under **Catalog&nbsp;> Customer Item Numbers**. The page lists every number of the configured owner level with its product, status, source, and last change, and it can be filtered by company, business unit (at the `company_business_unit` owner level), status, and source. From the list, an operator can do the following:

- Add a number for an owner and a product.
- Change the number or the status of an existing entry.
- Activate or deactivate an entry without deleting it.

The owner and the product of a stored entry cannot be changed, because together they identify it. To move a number to another owner or product, deactivate the entry and add a new one. Every change made in the Back Office sets the source to `back_office` and records the name of the user who made the change.

For details, see [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers.html).

## Customer item numbers in orders

When a buyer places an order, the shop stores the customer item number of each order item that is valid at that moment. The stored number does not change later, even when the mapping changes or the order is amended.

The stored number is shown in the following places:

- Order history and order details in the customer account, including bundled items.
- The **Create return** page.
- The invoice, under the item name.
- The order confirmation, order shipped, and order amendment emails.

On the order history page and on the company orders page, the buyer can search orders by customer item number. The search finds the number stored on the order items. A company user who can open an order of a colleague also sees the numbers stored on that order.

The Back Office order pages do not show customer item numbers.

## Customer item numbers in the Storefront API

The Storefront API returns and finds customer item numbers for the company user of the access token:

- `GET /catalog-search` and `GET /catalog-search-suggestions` find products by customer item number.
- The `concrete-products` resource has the `customerItemNumber` attribute. The attribute is also set when concrete products are included in a response, for example from cart items or shopping list items. To get the numbers with a search, include the concrete products. Concrete products are related to abstract products, so include both:

  - `GET /catalog-search?q=ACME&include=abstract-products,concrete-products`
  - `GET /catalog-search-suggestions?q=ACME&include=abstract-products,concrete-products`

  `include=concrete-products` alone returns no concrete products. A concrete product without a mapped number has an empty `customerItemNumber`, and requests without an access token of a company user return no number.

Guests and customers without a company user get the usual responses and no `customerItemNumber` value.

## Import customer item numbers

A shop operator imports customer item numbers in bulk using the `customer-item-number` data importer. The first column identifies the owner, and its content depends on the owner level:

| OWNER LEVEL | `owner` COLUMN | ADDITIONAL COLUMN |
| --- | --- | --- |
| Company | Company key | None |
| Company business unit | Company business unit key | None |
| Customer | Customer reference | `company_key`: the company of the customer |

```csv
owner,concrete_sku,customer_item_number
acme_corporation,011_30775359,ACME-1001
Ottom_ltd,011_30775359,OT-55-001
```

The importer behaves as follows:

- If the owner has no number for the product, the importer creates one. If the owner has a number, the importer replaces it. The last change wins between the import and the Storefront.
- The importer never deletes numbers. Numbers that are not in the file stay unchanged.
- Each row is saved separately. A row with an error, for example an unknown SKU or a duplicate number, is reported, and the other rows are imported.
- An imported row is always active. If the number of the product was deleted in the Storefront, the import activates it again.

## Validation rules

Every write path — the Storefront, the import, and the facade — applies the same rules:

| RULE | DETAILS |
| --- | --- |
| Required | An empty value or a value with spaces only is rejected. Leading and trailing spaces are removed before the save. |
| Length | Up to 255 characters. |
| Allowed characters | Letters, digits, space, and `- _ . / # + : ( )`. Control characters and characters outside the Basic Multilingual Plane are never allowed. |
| Unique per owner | One owner cannot use the same number for two products. The check ignores letter case. |
| One number per product | An owner has at most one number for a concrete product. |
| Limit per owner | An owner has at most 20,000 active numbers by default (can be changed in the configuration). Changing an existing number does not count against the limit. |

## Status and source of a customer item number

Each customer item number has the following properties:

- **Status**: active or inactive. When a company user deletes a number in the Storefront, the number becomes inactive. It is removed from the search and the Storefront pages, but stays in the database. When the company user or the import sets a number for the product again, the same record becomes active again. An inactive number does not block the same number on another product.
- **Source**: where the last change came from: `import`, `back_office`, or `storefront`.
- **Updated by**: the name of the user who made the last change. Empty for imported numbers.

## Configure the limit per owner in the Back Office

The maximum number of customer item numbers per owner is a Back Office setting. To change it, go to **Configuration&nbsp;> Catalog&nbsp;> Customer Item Numbers** and set **Item Numbers per Owner** in the **Limits** group. The default value is 20,000, and the minimum value is 1.

The limit applies to all stores, because an owner has one list of numbers for all stores. Creating a number above the limit fails with an error in the Storefront and in the import.

## Current constraints

- The customer account has no page to manage all numbers of the owner. Company users manage numbers on the product details page.
- Product listing pages and catalog cards do not show customer item numbers (because don't show product variants).
- The shop hides the "Did you mean" hint for an exact item number only with the Elasticsearch search, not with search providers connected through external search providers (like Algolia).

## Related Developer documents

| INSTALLATION GUIDES |
| --- |
| [Install the Customer Item Numbers feature](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html) |
