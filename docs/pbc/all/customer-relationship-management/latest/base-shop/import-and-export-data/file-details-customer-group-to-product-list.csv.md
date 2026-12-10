---
title: "File details: customer_group_to_product_list.csv"
description: Use the customer_group_to_product_list.csv file to assign product lists to customer groups in your Spryker shop.
template: data-import-template
last_updated: Dec 8, 2026
related:
  - title: Execution order of data importers in Demo Shop
    link: docs/dg/dev/data-import/latest/execution-order-of-data-importers.html
  - title: Install the B2B Customer Groups feature
    link: docs/pbc/all/customer-relationship-management/latest/base-shop/install-and-upgrade/install-features/install-the-b2b-customer-groups-feature.html
---

This document describes the `customer_group_to_product_list.csv` file to assign product lists to [customer groups](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html) in your Spryker shop. For how the product lists of a customer group apply to buyers, see [Product lists of a customer group](/docs/pbc/all/customer-relationship-management/latest/base-shop/customer-account-management-feature-overview/customer-groups-overview.html#product-lists-of-a-customer-group).

The file only adds assignments. It never removes an assignment, and it never creates or changes a customer group or a product list. Importing the same file again changes nothing, and a row that repeats an existing assignment is skipped.

## Import file dependencies

- [File details: customer_group.csv](/docs/pbc/all/customer-relationship-management/latest/base-shop/import-and-export-data/file-details-customer-group.csv.html)
- [File details: product_list.csv](/docs/pbc/all/product-information-management/latest/base-shop/import-and-export-data/file-details-product-list.csv.html)

## Import file parameters

| PARAMETER | REQUIRED | TYPE | REQUIREMENTS OR COMMENTS | DESCRIPTION |
| --- | --- | --- | --- | --- |
| customer_group_name | &check; | String | Compared ignoring case. When several groups match, the group with exactly this name is used. | Name of the customer group to assign the product list to. |
| product_list_key | &check; | String | Must match an existing product list. | Key of the product list from the [product_list.csv](/docs/pbc/all/product-information-management/latest/base-shop/import-and-export-data/file-details-product-list.csv.html) file. |

A row is rejected, and the other rows are still imported, when it has one of the following problems:

| PROBLEM | MESSAGE IN THE IMPORT REPORT |
| --- | --- |
| The customer group name is empty. | `The customer group name is empty.` |
| No customer group has the name. | `Customer group "{name}" was not found.` |
| Several customer groups have the name ignoring case, and none has exactly this name. | `Customer group name "{name}" matches more than one customer group.` |
| The product list key is empty. | `The product list key is empty.` |
| No product list has the key. | `Product list with key "{key}" was not found.` |

## Import file example

```csv
customer_group_name,product_list_key
Trial Accounts,pl-008
```

## Import file command

```bash
data:import customer-group-product-list
```
