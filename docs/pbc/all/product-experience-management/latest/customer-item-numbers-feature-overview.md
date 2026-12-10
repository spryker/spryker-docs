---
title: Customer Item Numbers feature overview
description: Let B2B buyers find, order, and track products with their own item numbers next to your SKU.
last_updated: Dec 10, 2026
template: concept-topic-template
---

Professional buyers rarely think in your SKUs. Distributors, OEMs, and the purchasing departments of industrial customers keep their own material numbers in their ERP systems, and their requisitions, bills of materials, and reorder lists use those numbers. These numbers are known as *customer item numbers*, customer part numbers, or customer material numbers.

If your shop does not know these numbers, every order starts with a translation step: the buyer looks up your SKU for each of their numbers, often in a spreadsheet that your sales team maintains for them. This step costs time, causes wrong orders, and moves simple reorders from the shop to email and phone.

The *Customer Item Numbers* feature removes this step. Your shop stores the numbers of each customer and links them to your products. For example, the buyer's number `ACME-1001` points to your product `011_30775359`. Buyers can then do the following:

- Find and order products with their own numbers.
- See their own number next to your SKU while they shop and check out.
- See their numbers on invoices, order emails, and in their order history.

## Business benefits

- **Faster reorders**: buyers paste or upload a list in their own numbers and get a filled cart, without looking up a single SKU.
- **Fewer wrong orders**: the buyer sees the number they know next to every item, so a wrong product is noticed before the order is placed.
- **Less manual work for your sales and service teams**: there are no mapping spreadsheets to send, and fewer orders arrive by email for manual entry.
- **Documents that fit the customer's process**: invoices and order emails show the buyer's numbers, so the goods receipt and the invoice check in the customer's ERP are easier.
- **A reason to order online**: buyers who find their products as quickly as in their own ERP have less reason to order by phone or email.

## Who shares a list of customer item numbers

Customer item numbers are available to buyers who shop on behalf of a company. Guests and private customers shop without them.

Numbers are kept in lists. Everyone who shares a list sees and uses the same numbers. Depending on how your customers work, one list can belong to a whole company, to one of its business units, such as a plant or a branch, or to a single buyer:

| ONE LIST PER | WHO SHARES IT | EXAMPLE |
| --- | --- | --- |
| Company (default) | All buyers of the company | ACME Corporation uses one list in all its plants. |
| Business unit | All buyers of one business unit | The ACME Berlin and ACME Munich plants each have their own list. |
| Buyer | One buyer of one company | Every buyer of ACME has a personal list. |

The company, business unit, or buyer that a list belongs to is called the *owner* of the list.

Your shop uses one of these levels for all customers. Choose the level before you load the first numbers: changing it after go-live means deleting all numbers and loading them again.

## How buyers find products by their own numbers

Buyers can enter their own item number wherever they can enter a SKU or a product name:

- **Search**: the product with the exact number comes first, followed by products whose numbers start with the entered text.
- **Search suggestions**: matching numbers appear while the buyer types.
- **Quick order**: buyers type numbers row by row, paste a list, or upload a file. The shop replaces each customer item number with the matching product.
- **Quick add to cart** on the cart page.
- **Image-to-cart**: numbers recognized in an uploaded image, for example a photo of a parts list, find products too.

![Search suggestions for a customer item number](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/customer-item-numbers/customer-item-number-search-suggestions.png)

The search is forgiving with typing. It ignores letter case and separators, so `ACME 1002`, `acme-1002`, and `ACME.1002` all find `ACME-1002`. Products found by SKU or by name also show the buyer's own number, when one exists.

## Where buyers see their numbers

When a buyer has a number for a product, the shop shows it under the SKU, for example **Your item no.: ACME-1001**.

![Customer item number on the product details page](https://spryker.s3.eu-central-1.amazonaws.com/docs/pbc/all/product-experience-management/customer-item-numbers/customer-item-number-product-details-page.png)

The number appears on the following pages:

- Product details page. For a product with several variants, the number appears after the buyer selects a variant.
- Cart and cart preview.
- Checkout.
- Shopping lists, including the printed shopping list.
- Quote requests.

Each buyer always sees the numbers of their own list. In a cart or a shopping list shared between colleagues, every buyer sees the numbers they know.

## Buyers maintain their own numbers

You can let your customers keep their numbers up to date themselves. Buyers who have the **Manage customer item numbers** permission can add, change, or remove the number of a product on its product details page. Other buyers see the number but cannot change it.

A change applies to the whole list. For example, when the lists are kept per company, a buyer who changes a number changes it for all buyers of the company. Changes appear in the shop within a few minutes. By default, the administrator role of a new company has this permission.

## Customer item numbers in orders and documents

When a buyer places an order, the shop saves the customer item number of each item with the order. The order keeps this number, even if the number is changed later.

The saved number is shown in the following places:

- Order history and order details in the buyer's account.
- Returns.
- Invoices.
- Order confirmation, shipping, and order change emails.

Buyers can search their order history and the orders of their company by customer item number.

The order pages of the Back Office do not show customer item numbers.

## Manage customer item numbers in the Back Office

Your team can maintain the numbers of any customer in the Back Office, under **Catalog&nbsp;> Customer Item Numbers**. This is useful for single changes, for example when a buyer reports a wrong number or asks you to add one. The list shows every number with its product and status, where the last change came from, and who made it. Your team can do the following:

- Add a number for a customer and a product.
- Change a number.
- Deactivate a number without deleting it, and activate it again.

For details, see [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers.html).

## Import customer item numbers

For onboarding a customer or for large updates, load the numbers from a file. Customers usually provide their numbers as an export from their ERP system or as a spreadsheet. Each row of the file links one number of one customer to one of your products:

| CUSTOMER | YOUR SKU | CUSTOMER ITEM NUMBER |
| --- | --- | --- |
| ACME Corporation | 011_30775359 | ACME-1001 |
| Ottom Ltd | 011_30775359 | OT-55-001 |

An import works as follows:

- A new number is added. A number for a product that already has one replaces the old number.
- Numbers that are not in the file stay unchanged. An import never deletes numbers.
- A row with an error, for example an unknown product, is reported, and the other rows are still imported.
- An imported number is always active, even if a buyer removed it earlier.

Your development team sets up the import. For the file format, see [Install the Customer Item Numbers feature](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html).

## Rules for customer item numbers

The same rules apply to numbers entered by buyers, by your team in the Back Office, and through the import:

- A number can have up to 255 characters: letters, digits, spaces, and the characters `- _ . / # + : ( )`.
- Each product has at most one number in a list.
- In one list, a number can belong to only one product. `ACME-1001` and `acme-1001` count as the same number.
- A list can have up to 20,000 numbers by default. You can change this limit.

When a buyer removes a number, the shop does not delete it, but deactivates it. A deactivated number is no longer shown or found, and it can be set again later.

## Configure the limit per owner in the Back Office

To change the maximum number of customer item numbers in one list, go to **Configuration&nbsp;> Catalog&nbsp;> Customer Item Numbers** and set **Item Numbers per Owner** in the **Limits** group. The default value is 20,000.

The limit applies to all stores, because a list is the same in all stores. When a list reaches the limit, buyers and imports cannot add more numbers, but they can still change existing ones.

## Current constraints

- Buyers have no page in their account that lists all their numbers. They manage numbers on the product details pages.
- Product listing pages do not show customer item numbers, because these pages show products, not their individual variants.
- Finding products by customer item number in the search and in the search suggestions requires the default Elasticsearch search. External search providers, for example Algolia, are not supported.

## Related Business User documents

| BACK OFFICE USER GUIDES |
| --- |
| [Manage customer item numbers in the Back Office](/docs/pbc/all/product-experience-management/latest/manage-in-the-back-office/manage-customer-item-numbers.html) |

## Related Developer documents

| INSTALLATION GUIDES |
| --- |
| [Install the Customer Item Numbers feature](/docs/pbc/all/product-experience-management/latest/install/install-the-customer-item-numbers-feature.html) |
