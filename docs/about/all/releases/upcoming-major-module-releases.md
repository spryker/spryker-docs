---
title: Upcoming major module releases
description: Learn what modules and when will have the next major versions release
last_updated: Dec 3, 2026
template: concept-topic-template
---


This document lists all upcoming [major module releases](/docs/dg/dev/architecture/module-api/semantic-versioning-major-vs.-minor-vs.-patch-release.html). Major module releases may require additional development effort during an upgrade, so we recommend planning ahead.

| MODULE | DATE | REASON FOR THE MAJOR VERSION |
| --- | --- | --- |
| CartPage 4.0.0 | Dec 04 2026 | An async cart answer re-renders only the parts of the cart page that changed, rows far below the screen load on scroll, and the quote is validated in the background instead of in every cart action. The cart actions are always async: the synchronous actions and their routes (`cart/remove`, `cart/change/quantity`, `cart/update`, `cart/quick-add/{sku}`), the async and ajax switches of `CartPageConfig`, the deprecated widget plugins and the `cart-item` molecule are removed. The module requires `spryker-shop/shop-ui` 2.11.0 or later. Projects must register `MemoizedIncludeEventDispatcherPlugin`, move their cart forms and links to the `cart/async/*` routes, and keep the quote validation blocks in an overridden `page-layout-cart`. For the steps, see [Upgrade the CartPage module](/docs/pbc/all/cart-and-checkout/latest/base-shop/install-and-upgrade/upgrade-modules/upgrade-the-cartpage-module.html). |

