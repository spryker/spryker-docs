---
title: Customer Item Numbers feature overview
description: Let B2B buyers find, order, and track products with their own item numbers next to your SKU.
last_updated: Dec 10, 2026
template: concept-topic-template
---

Professional buyers rarely think in terms of your SKUs. Distributors, OEMs, and purchasing departments at industrial companies maintain their own material numbers in their ERP systems. They use these numbers in requisitions, bills of materials, and reorder lists. These numbers are known as *customer item numbers*, customer part numbers, or customer material numbers.

If your shop does not recognize these numbers, every order starts with a translation step: buyers must look up your SKU for each customer item number, often in a spreadsheet maintained by your sales team. This process takes time, increases the risk of incorrect orders, and forces buyers to place simple reorders by email or phone instead of through the shop.

The *Customer Item Numbers* feature removes this step. Your shop stores each customer's item numbers and links them to your products. For example, the customer item number `ACME-1001` is linked to your product `011_30775359`. Buyers can then:

- Find and order products with their own numbers.
- See their own number next to your SKU while they shop and check out.
- See their numbers on invoices, order emails, and in their order history.

## Business benefits

- **Faster reorders**: Buyers can paste or upload a list of their own item numbers and get a filled cart without looking up individual SKUs.
- **Fewer incorrect orders**: Buyers see their own item numbers next to each product, making it easier to identify incorrect products before placing an order.
- **Less manual work for sales and service teams**: Your teams no longer need to send mapping spreadsheets or manually enter as many orders received by email.
- **Documents that fit the customer's processes**: Invoices and order emails include the buyer's item numbers, making it easier to reconcile goods receipts and invoices in the customer's ERP system.
- **More online orders**: Buyers who can find products as quickly as they can in their own ERP system have less reason to order by phone or email.

## Who shares a list of customer item numbers

Customer item numbers are available to buyers who shop on behalf of a company. Guest users and private customers cannot use customer item numbers.

Customer item numbers are stored in lists. Everyone who shares a list can view and use the same numbers. Depending on your customers' organizational structure, a list can belong to a company, one of its business units (such as a plant or branch), or an individual buyer:

| LIST OWNER | WHO CAN ACCESS THE LIST | EXAMPLE |
| --- | --- | --- |
| Company (default) | All buyers of the company | ACME Corporation uses one list in all its plants. |
| Business unit | All buyers of one business unit | The ACME Berlin and ACME Munich plants each have their own list. |
| Buyer | One buyer of one company | Every buyer of ACME has a personal list. |

The company, business unit, or buyer that a list belongs to is called the *owner* of the list.

Your shop uses one ownership level for all customers. Choose the level before importing the first customer item numbers. Changing the ownership level after go-live requires you to delete all existing numbers and import them again.

## How buyers find products by their own numbers

Buyers can enter their customer item numbers wherever they can enter a SKU or a product name:

- **Search**: The product with an exact customer item number match appears first, followed by products with customer item numbers that start with the entered text.
- **Search suggestions**: Matching customer item numbers appear as buyers type.
- **Quick order**: Buyers can enter customer item numbers row by row, paste a list of numbers, or upload a file. The shop matches each customer item number to the corresponding product.
- **Quick add to cart** on the cart page.
- **Image-to-cart**: Customer item numbers recognized in an uploaded image, for example a photo of a parts list, find products too.

![Search suggestions displaying products that match a customer item number](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/customer-item-numbers/customer-item-number-search-suggestions.png)

The search ignores letter case and separators. For example, `ACME 1002`, `acme-1002`, and `ACME.1002` all match `ACME-1002`. Products found by SKU or name also display the buyer's customer item number, if one exists.

## Where buyers see their numbers

When a buyer has a customer item number for a product, the shop displays it below the SKU. For example: **Your item no.: ACME-1001**.

![Customer item number on the product details page](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/customer-item-numbers/customer-item-number-product-details-page.png)

The number appears on the following pages:

- Product details page: For products with multiple variants, the customer item number appears after the buyer selects a variant.
- Cart and cart preview.
- Checkout.
- Shopping lists, including the printed shopping list.
- Quote requests.

Each buyer sees the customer item numbers from their own list. In a cart or shopping list shared with colleagues, each buyer sees the customer item numbers associated with their own list.

## Buyers maintain their own numbers

You can allow customers to maintain their own customer item numbers. Buyers with the **Manage customer item numbers** permission can add, update, or remove a product's customer item number on the product details page. Other buyers can view the number but cannot change it.

Changes apply to the entire list. For example, if lists are configured at the company level, a buyer who updates a customer item number changes it for all buyers in that company. Changes appear in the shop within a few minutes. By default, buyers with the administrator role in a new company have this permission.

## Customer item numbers in orders and documents

When a buyer places an order, the shop saves each item's customer item number with the order. The saved number remains unchanged, even if the customer item number changes later.

The saved number is shown in the following places:

- Order history and order details in the buyer's account.
- Returns.
- Invoices.
- Order confirmation, shipping, and order change emails.

Buyers can search their order history and the orders of their company by customer item number.

The order pages of the Back Office do not show customer item numbers.

## Manage customer item numbers in the Back Office

Your team can manage the customer item numbers of any customer in the Back Office under **Catalog&nbsp;> Customer Item Numbers**. This is useful for individual updates, such as correcting an incorrect number reported by a buyer or adding a new number. The list displays each number, its associated product and status, the source of the last change, and the user who made it. Your team can:

- Add a number for a customer and a product.
- Change a number.
- Deactivate a number without deleting it, and activate it again.

For details, see [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers.html).

## Import customer item numbers

To onboard a customer or apply bulk updates, import customer item numbers from a file. Customers usually provide these numbers as an export from their ERP system or as a spreadsheet. Each row links one customer's item number to one of your products:

| CUSTOMER | YOUR SKU | CUSTOMER ITEM NUMBER |
| --- | --- | --- |
| ACME Corporation | 011_30775359 | ACME-1001 |
| Ottom Ltd | 011_30775359 | OT-55-001 |

An import works as follows:

- New customer item numbers are added. If a product already has a customer item number in the list, the import replaces the existing number.
- Customer item numbers that are not included in the file remain unchanged. The import does not delete them.
- Rows containing errors, such as references to unknown products, are reported. The import continues processing the remaining rows.
- Imported customer item numbers are always active, even if they were deactivated earlier.

Your development team sets up the import. For the file format, see [Install the Customer Item Numbers feature](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html).

## Rules for customer item numbers

The same rules apply to numbers entered by buyers, by your team in the Back Office, and through the import:

- A customer item number can contain up to 255 characters, including letters, digits, spaces, and the following special characters: `- _ . / # + : ( )`.
- Each product can have only one customer item number in a list.
- Each customer item number can be assigned to only one product in a list. Letter case does not matter: `ACME-1001` and `acme-1001` are the same number.
- Each list can contain up to 20,000 customer item numbers by default. You can change this limit.

When a buyer removes a customer item number, the shop deactivates it instead of deleting it. Deactivated numbers are no longer displayed or returned in search results, but they can be added again later.

## Configure the limit per owner in the Back Office

To change the maximum number of customer item numbers allowed in a list, go to **Configuration&nbsp;> Catalog&nbsp;> Customer Item Numbers** and update **Item Numbers per Owner** in the **Limits** group. The default limit is 20,000.

The limit applies to all stores, because a list is the same in all stores. When a list reaches the limit, buyers and imports cannot add more numbers, but they can still change existing ones.

## Current constraints

- Buyers cannot view all their customer item numbers on a single page in their account. They manage these numbers on individual product details pages.
- Product listing pages do not display customer item numbers because they show products rather than individual product variants.
- Finding products by customer item number in the search and in the search suggestions requires the default Elasticsearch search. External search providers, such as Algolia, are not supported.

## Related Business User documents

| BACK OFFICE USER GUIDES |
| --- |
| [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers.html) |

## Related Developer documents

| INSTALLATION GUIDES |
| --- |
| [Install the Customer Item Numbers feature](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html) |
