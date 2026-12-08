---
title: Product Lists feature overview
description: Product lists is a Spryker Commerce OS feature that lets you create product lists.
last_updated: Dec 8, 2026
template: concept-topic-template
originalLink: https://documentation.spryker.com/2021080/docs/product-lists-feature-overview
originalArticleId: 31ff5f0d-f1c1-4a6e-91aa-52a9b5205bea
redirect_from:
  - /2021080/docs/product-lists-feature-overview
  - /2021080/docs/en/product-lists-feature-overview
  - /docs/product-lists-feature-overview
  - /docs/en/product-lists-feature-overview
  - /docs/scos/user/features/202200.0/product-lists-feature-overview.html
  - /docs/product-lists
  - /docs/scos/dev/feature-walkthroughs/202200.0/product-lists-feature-walkthrough.html  
  - /docs/scos/dev/feature-walkthroughs/202311.0/product-lists-feature-walkthrough.html  
  - /docs/scos/user/features/202311.0/product-lists-feature-overview.html
  - /docs/pbc/all/product-information-management/202311.0/feature-overviews/product-lists-feature-overview.html
  - /docs/pbc/all/product-information-management/202204.0/base-shop/feature-overviews/product-lists-feature-overview.html
  - /docs/scos/user/features/201907.0/product-lists-feature-overview.html
  - /docs/scos/user/features/202005.0/product-lists-feature-overview.html
---

The *Product Lists* feature lets you configure product availability for specific companies by adding their products to an excludelist or allowlist. For example, if you want to hide some products, or even a category, from a company you've signed a contract with, with this feature, you can create an excludelist of those products and assign it to the company. This prevents the company from purchasing products from the excludelist.

You can apply a product list to buyers in the following ways:

- Assign it to a merchant relationship. The product list applies to the business units of the relationship.
- Assign it to a customer group. With the B2B Customer Groups feature, the product list applies to the customers of the group and, if enabled, to the company users of its companies and business units. For details, see [Product lists of a customer group](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html#product-lists-of-a-customer-group).

A buyer gets the product lists from all of these sources together. When a buyer has at least one whitelist, the buyer sees only the products of all their whitelists combined.

<!-- add a link Enable Barcode Generator for your project -->

## Related Business User documents

|BACK OFFICE USER GUIDES|
|---|
| [Create product lists](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/manage-in-the-back-office/product-lists/create-product-lists.html)  |
| [Edit product lists](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/manage-in-the-back-office/product-lists/edit-product-lists.html)  |
| [Manage customer groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/manage-in-the-back-office/manage-customer-groups.html)  |

## Related Developer documents

|INSTALLATION GUIDES |
|---------|
| [Product Lists feature integration](/docs/pbc/all/product-information-management/{{page.version}}/base-shop/install-and-upgrade/install-features/install-the-product-lists-catalog-feature.html) |
| [Install product lists per customer group](/docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-b2b-customer-groups-feature.html#install-product-lists-per-customer-group) |
